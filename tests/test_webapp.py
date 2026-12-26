import http.client
import json
import threading
import unittest

from pesif.webapp import (
    MAX_REQUEST_BYTES,
    create_server,
    dashboard_metadata,
)


class PESIFStudioHttpTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method, path, payload=None, headers=None, raw_body=None):
        request_headers = dict(headers or {})
        body = raw_body
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            request_headers.setdefault("Content-Type", "application/json")
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request(method, path, body=body, headers=request_headers)
        response = connection.getresponse()
        status = response.status
        response_headers = dict(response.getheaders())
        content = response.read()
        connection.close()
        try:
            result = json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            result = content.decode("utf-8", errors="replace")
        return status, response_headers, result

    def test_health_and_metadata_are_available(self):
        status, _, health = self.request("GET", "/api/v1/health")
        self.assertEqual(status, 200)
        self.assertEqual(health["status"], "ok")

        status, _, metadata = self.request("GET", "/api/v1/metadata")
        self.assertEqual(status, 200)
        self.assertEqual(metadata["application"], "PESIF Studio")
        self.assertEqual(metadata["model"]["version"], "0.3.0")
        self.assertEqual(len(metadata["example_scenarios"]), 3)

    def test_dashboard_assets_include_security_headers(self):
        status, headers, page = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("PESIF Studio", page)
        self.assertIn("default-src 'self'", headers["Content-Security-Policy"])
        self.assertEqual(headers["X-Frame-Options"], "DENY")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

        status, _, script = self.request("GET", "/app.js")
        self.assertEqual(status, 200)
        self.assertIn("/api/v1/simulate", script)

        status, _, stylesheet = self.request("GET", "/app.css")
        self.assertEqual(status, 200)
        self.assertIn("--accent", stylesheet)

    def test_simulation_endpoint_runs_existing_model(self):
        status, _, report = self.request(
            "POST",
            "/api/v1/simulate",
            {"scenario": {"name": "HTTP smoke", "years": 4}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(report["scenario"]["name"], "HTTP smoke")
        self.assertEqual(len(report["records"]), 4)

    def test_ensemble_endpoint_is_reproducible_and_bounded(self):
        payload = {
            "scenario": {"years": 4},
            "ranges": {"annual_emissions_gtco2": {"min": 30, "max": 40}},
            "runs": 8,
            "seed": 17,
        }
        first_status, _, first = self.request("POST", "/api/v1/ensemble", payload)
        second_status, _, second = self.request("POST", "/api/v1/ensemble", payload)
        self.assertEqual(first_status, 200)
        self.assertEqual(second_status, 200)
        self.assertEqual(first, second)
        self.assertEqual(first["simulated_steps"], 32)

    def test_sensitivity_endpoint_returns_sweep(self):
        status, _, report = self.request(
            "POST",
            "/api/v1/sensitivity",
            {
                "scenario": {"years": 4},
                "ranges": {"annual_emissions_gtco2": {"min": 30, "max": 40}},
                "steps": 3,
            },
        )
        self.assertEqual(status, 200)
        self.assertEqual(report["evaluations"], 3)
        self.assertEqual(len(report["sweeps"]), 1)

    def test_comparison_endpoint_requires_and_compares_aligned_scenarios(self):
        status, _, report = self.request(
            "POST",
            "/api/v1/compare",
            {
                "scenarios": [
                    {"name": "Baseline", "years": 4},
                    {
                        "name": "Lower emissions",
                        "years": 4,
                        "annual_emissions_gtco2": 25,
                    },
                ]
            },
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(report["scenarios"]), 2)
        self.assertEqual(len(report["ranking_by_final_temperature_ascending"]), 2)

    def test_duplicate_json_keys_are_rejected(self):
        status, _, result = self.request(
            "POST",
            "/api/v1/simulate",
            headers={"Content-Type": "application/json"},
            raw_body=b'{"scenario":{"years":3,"years":4}}',
        )
        self.assertEqual(status, 400)
        self.assertEqual(result["error"]["code"], "invalid_json")

    def test_invalid_scenario_returns_structured_error(self):
        status, _, result = self.request(
            "POST",
            "/api/v1/simulate",
            {"scenario": {"years": 0}},
        )
        self.assertEqual(status, 400)
        self.assertEqual(result["error"]["code"], "invalid_request")

    def test_cross_origin_requests_are_rejected(self):
        status, _, result = self.request(
            "POST",
            "/api/v1/simulate",
            {"scenario": {"years": 2}},
            headers={"Origin": "http://attacker.example"},
        )
        self.assertEqual(status, 403)
        self.assertEqual(result["error"]["code"], "cross_origin")

    def test_untrusted_host_header_is_rejected(self):
        status, _, result = self.request(
            "GET",
            "/api/v1/health",
            headers={"Host": f"attacker.example:{self.port}"},
        )
        self.assertEqual(status, 403)
        self.assertEqual(result["error"]["code"], "invalid_host")

    def test_non_json_and_oversized_requests_are_rejected(self):
        status, _, media_error = self.request(
            "POST",
            "/api/v1/simulate",
            raw_body=b"{}",
            headers={"Content-Type": "text/plain"},
        )
        self.assertEqual(status, 415)
        self.assertEqual(media_error["error"]["code"], "unsupported_media_type")

        status, _, size_error = self.request(
            "POST",
            "/api/v1/simulate",
            raw_body=b"",
            headers={
                "Content-Type": "application/json",
                "Content-Length": str(MAX_REQUEST_BYTES + 1),
            },
        )
        self.assertEqual(status, 413)
        self.assertEqual(size_error["error"]["code"], "request_too_large")

    def test_unknown_paths_return_not_found(self):
        status, _, result = self.request("GET", "/private/config")
        self.assertEqual(status, 404)
        self.assertEqual(result["error"]["code"], "not_found")


class PESIFStudioConfigurationTests(unittest.TestCase):
    def test_server_refuses_non_loopback_interfaces(self):
        with self.assertRaisesRegex(ValueError, "loopback"):
            create_server(host="0.0.0.0", port=8765)

    def test_dashboard_metadata_has_documented_analysis_limits(self):
        metadata = dashboard_metadata()
        self.assertEqual(metadata["limits"]["scenario_years"], 500)
        self.assertEqual(metadata["limits"]["ensemble_steps"], 250_000)
        self.assertEqual(metadata["limits"]["concurrent_analyses"], 2)


if __name__ == "__main__":
    unittest.main()
