"""Local-only HTTP application for PESIF Studio.

The dashboard binds to a loopback IP address only. It has no remote hosting,
authentication, database, telemetry, or outbound network integration.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import logging
import socket
import threading
import webbrowser
from dataclasses import asdict, replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from typing import Any
from urllib.parse import urlsplit

from . import __version__
from .analysis import compare_scenarios, run_ensemble, run_sensitivity
from .io import loads_json
from .model import (
    MODEL_NAME,
    MODEL_NOTICE,
    MODEL_VERSION,
    ScenarioConfig,
    run_simulation,
)

MAX_REQUEST_BYTES = 1_048_576
MAX_CONCURRENT_ANALYSES = 2
STATIC_ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
logger = logging.getLogger("pesif.web")


def _validate_object(
    payload: Any,
    *,
    required: set[str],
    optional: set[str] | None = None,
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise TypeError("request body must be a JSON object")
    optional = optional or set()
    missing = sorted(required - set(payload))
    unknown = sorted(set(payload) - required - optional)
    if missing:
        raise ValueError(f"missing request field(s): {', '.join(missing)}")
    if unknown:
        raise ValueError(f"unknown request field(s): {', '.join(unknown)}")
    return payload


def _scenario(payload: dict[str, Any]) -> ScenarioConfig:
    return ScenarioConfig.from_mapping(payload["scenario"])


def dashboard_metadata() -> dict[str, Any]:
    """Return built-in presets and controls for the offline dashboard."""
    baseline = ScenarioConfig()
    accelerated = replace(
        baseline,
        name="Accelerated reduction",
        annual_emissions_growth_rate=-0.07,
        sink_fraction_of_excess_co2=0.018,
    )
    stress = replace(
        baseline,
        name="Higher-emissions stress case",
        annual_emissions_gtco2=45.0,
        annual_emissions_growth_rate=0.005,
        sink_fraction_of_excess_co2=0.012,
        equilibrium_climate_sensitivity_c=3.5,
    )
    ranges = {
        "annual_emissions_gtco2": {"min": 30.0, "max": 45.0},
        "annual_emissions_growth_rate": {"min": -0.06, "max": -0.01},
        "sink_fraction_of_excess_co2": {"min": 0.01, "max": 0.02},
        "equilibrium_climate_sensitivity_c": {"min": 2.0, "max": 4.0},
        "temperature_adjustment_fraction": {"min": 0.03, "max": 0.08},
    }
    return {
        "application": "PESIF Studio",
        "application_version": __version__,
        "model": {
            "name": MODEL_NAME,
            "version": MODEL_VERSION,
            "notice": MODEL_NOTICE,
        },
        "default_scenario": asdict(baseline),
        "example_scenarios": [
            asdict(baseline),
            asdict(accelerated),
            asdict(stress),
        ],
        "example_ranges": ranges,
        "limits": {
            "scenario_years": 500,
            "ensemble_runs": 10_000,
            "ensemble_steps": 250_000,
            "sensitivity_steps": 51,
            "sensitivity_evaluations": 255,
            "request_bytes": MAX_REQUEST_BYTES,
            "concurrent_analyses": MAX_CONCURRENT_ANALYSES,
        },
    }


def dispatch_api(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Validate and execute one versioned dashboard API operation."""
    if path == "/api/v1/simulate":
        _validate_object(payload, required={"scenario"})
        return run_simulation(_scenario(payload)).to_dict()

    if path == "/api/v1/ensemble":
        _validate_object(
            payload,
            required={"scenario", "ranges"},
            optional={"runs", "seed"},
        )
        return run_ensemble(
            _scenario(payload),
            payload["ranges"],
            runs=payload.get("runs", 1000),
            seed=payload.get("seed", 42),
        )

    if path == "/api/v1/sensitivity":
        _validate_object(
            payload,
            required={"scenario", "ranges"},
            optional={"steps"},
        )
        return run_sensitivity(
            _scenario(payload),
            payload["ranges"],
            steps=payload.get("steps", 7),
        )

    if path == "/api/v1/compare":
        _validate_object(payload, required={"scenarios"})
        raw_scenarios = payload["scenarios"]
        if not isinstance(raw_scenarios, list):
            raise TypeError("scenarios must be a JSON array")
        scenarios = [ScenarioConfig.from_mapping(item) for item in raw_scenarios]
        return compare_scenarios(scenarios)

    raise LookupError("API endpoint not found")


class PESIFRequestHandler(BaseHTTPRequestHandler):
    """Small same-origin JSON API and static-file handler."""

    server_version = "PESIF"
    sys_version = ""

    def _allowed_hosts(self) -> set[str]:
        address = self.server.server_address[0]
        port = self.server.server_address[1]
        if ":" in address:
            values = {f"[{address}]:{port}", f"[::1]:{port}"}
        else:
            values = {f"{address}:{port}", f"localhost:{port}"}
            if ipaddress.ip_address(address).is_loopback:
                values.add(f"127.0.0.1:{port}")
        return {value.lower() for value in values}

    def _request_is_local(self) -> bool:
        host = self.headers.get("Host", "").strip().lower()
        if not host or host not in self._allowed_hosts():
            self._send_json(403, {"error": {"code": "invalid_host", "message": "Host header is not allowed."}})
            return False
        origin = self.headers.get("Origin")
        if origin:
            try:
                parsed = urlsplit(origin)
            except ValueError:
                parsed = None
            if parsed is None or parsed.scheme != "http" or parsed.netloc.lower() != host:
                self._send_json(403, {"error": {"code": "cross_origin", "message": "Cross-origin requests are not allowed."}})
                return False
        fetch_site = self.headers.get("Sec-Fetch-Site", "").lower()
        if fetch_site and fetch_site not in {"same-origin", "none"}:
            self._send_json(403, {"error": {"code": "cross_site", "message": "Cross-site requests are not allowed."}})
            return False
        return True

    def _send_bytes(
        self,
        status: int,
        content: bytes,
        content_type: str,
        *,
        no_store: bool = True,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
        )
        self.send_header("Cache-Control", "no-store" if no_store else "no-cache")
        self.end_headers()
        if content:
            self.wfile.write(content)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        encoded = json.dumps(
            payload,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")
        self._send_bytes(status, encoded, "application/json; charset=utf-8")

    def do_GET(self) -> None:
        if not self._request_is_local():
            return
        path = urlsplit(self.path).path
        if path == "/api/v1/health":
            self._send_json(
                200,
                {"status": "ok", "application": "PESIF Studio", "version": __version__},
            )
            return
        if path == "/api/v1/metadata":
            self._send_json(200, dashboard_metadata())
            return
        asset = STATIC_ASSETS.get(path)
        if asset is None:
            self._send_json(404, {"error": {"code": "not_found", "message": "Resource not found."}})
            return
        filename, content_type = asset
        try:
            content = files("pesif").joinpath("web", filename).read_bytes()
        except OSError:
            logger.exception("Dashboard asset could not be loaded: %s", filename)
            self._send_json(500, {"error": {"code": "asset_unavailable", "message": "Dashboard asset is unavailable."}})
            return
        self._send_bytes(200, content, content_type, no_store=False)

    def do_POST(self) -> None:
        if not self._request_is_local():
            return
        path = urlsplit(self.path).path
        if path not in {
            "/api/v1/simulate",
            "/api/v1/ensemble",
            "/api/v1/sensitivity",
            "/api/v1/compare",
        }:
            self._send_json(404, {"error": {"code": "not_found", "message": "API endpoint not found."}})
            return

        if self.headers.get("Transfer-Encoding"):
            self._send_json(400, {"error": {"code": "invalid_transfer", "message": "Transfer-Encoding is not supported."}})
            return
        content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            self._send_json(415, {"error": {"code": "unsupported_media_type", "message": "Use Content-Type: application/json."}})
            return
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            content_length = -1
        if content_length <= 0:
            self._send_json(400, {"error": {"code": "invalid_length", "message": "A positive Content-Length is required."}})
            return
        if content_length > MAX_REQUEST_BYTES:
            self._send_json(413, {"error": {"code": "request_too_large", "message": "Request body exceeds the 1 MiB limit."}})
            return

        raw = self.rfile.read(content_length)
        if len(raw) != content_length:
            self._send_json(400, {"error": {"code": "incomplete_body", "message": "Request body was incomplete."}})
            return
        try:
            payload = loads_json(raw.decode("utf-8"), source="request body")
            if not isinstance(payload, dict):
                raise TypeError("request body must be a JSON object")
        except (UnicodeError, TypeError, ValueError) as exc:
            self._send_json(400, {"error": {"code": "invalid_json", "message": str(exc)}})
            return

        semaphore = self.server.compute_semaphore
        if not semaphore.acquire(blocking=False):
            self._send_json(429, {"error": {"code": "busy", "message": "PESIF is processing other analyses. Retry shortly."}})
            return
        try:
            result = dispatch_api(path, payload)
            self._send_json(200, result)
        except LookupError as exc:
            self._send_json(404, {"error": {"code": "not_found", "message": str(exc)}})
        except ArithmeticError as exc:
            self._send_json(422, {"error": {"code": "simulation_error", "message": str(exc)}})
        except (TypeError, ValueError, KeyError) as exc:
            self._send_json(400, {"error": {"code": "invalid_request", "message": str(exc)}})
        except Exception:
            logger.exception("Unexpected dashboard API failure at %s", path)
            self._send_json(500, {"error": {"code": "internal_error", "message": "The operation failed unexpectedly. Check the local application log."}})
        finally:
            semaphore.release()

    def log_message(self, format: str, *args: Any) -> None:
        logger.info("%s - %s", self.address_string(), format % args)


class PESIFHTTPServer(ThreadingHTTPServer):
    """Threaded server with bounded concurrent analysis execution."""

    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 16

    def __init__(self, address: tuple[str, int]):
        self.address_family = socket.AF_INET6 if ":" in address[0] else socket.AF_INET
        super().__init__(address, PESIFRequestHandler)
        self.compute_semaphore = threading.BoundedSemaphore(MAX_CONCURRENT_ANALYSES)


def create_server(host: str = "127.0.0.1", port: int = 8765) -> PESIFHTTPServer:
    """Create a local-only server; non-loopback binding is deliberately refused."""
    try:
        address = ipaddress.ip_address(host)
    except ValueError as exc:
        raise ValueError("host must be a loopback IP address such as 127.0.0.1 or ::1") from exc
    if not address.is_loopback:
        raise ValueError("PESIF Studio only supports loopback binding; remote exposure is disabled")
    if isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535:
        raise ValueError("port must be an integer between 0 and 65535")
    return PESIFHTTPServer((str(address), port))


def _port(value: str) -> int:
    try:
        port = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("port must be an integer") from exc
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be between 1 and 65535")
    return port


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pesif serve",
        description="Launch PESIF Studio as a local-only browser application.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="loopback IP to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=_port, default=8765, help="local TCP port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser automatically")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        server = create_server(args.host, args.port)
    except (OSError, ValueError) as exc:
        print(f"pesif serve: error: {exc}")
        return 2

    address = server.server_address[0]
    if ":" in address:
        url = f"http://[{address}]:{server.server_address[1]}/"
    else:
        url = f"http://{address}:{server.server_address[1]}/"
    print(f"PESIF Studio is running at {url}")
    print("Local-only mode. Press Ctrl+C to stop the server.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        with server:
            server.serve_forever()
    except KeyboardInterrupt:
        print("\nPESIF Studio stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
