# PESIF Studio: installation and deployment

PESIF Studio is an optional local browser interface over the existing Python model and analysis library. It ships inside the `pesif` package and uses only the Python standard library plus packaged HTML, CSS, and JavaScript.

## Requirements

- Python 3.11 or later.
- A modern browser.
- No Node.js, database, API key, cloud account, or internet connection is required at runtime.

## Install and launch

From a source checkout, install the package:

```bash
python -m pip install .
```

Launch the browser application:

```bash
pesif serve
```

The server opens `http://127.0.0.1:8765/`. The browser can also be opened manually at that URL.

PowerShell example:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .
pesif serve
```

Other commands:

```bash
python -m pesif serve --help
pesif-web --help
python -m pesif serve --port 8787 --no-browser
```

The server accepts a numeric loopback IP address only. Port values are 1–65535 for the CLI. The program refuses `0.0.0.0`, public IP addresses, and other non-loopback interfaces. `create_server(..., port=0)` is available for test code to request an operating-system-assigned ephemeral port.

Press Ctrl+C in the terminal to stop the application.

## Workspaces

- **Overview:** local engine status and navigation.
- **Simulation:** edit the full scenario, load three built-in examples, import/export JSON, render annual CO₂ and temperature charts, and download results as CSV or JSON.
- **Ensemble lab:** run seeded independent-uniform samples across validated parameter ranges.
- **Sensitivity:** run bounded one-at-a-time parameter sweeps.
- **Compare:** compare 2–25 unique scenarios sharing the same start year and horizon.

The dashboard holds the current scenario/results in browser memory. It does not persist them to a database or browser storage. Use the download controls when a durable copy is needed.

## HTTP API

All endpoints are same-origin under `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Readiness and application version |
| GET | `/api/v1/metadata` | Model notice, defaults, examples, and workload limits |
| POST | `/api/v1/simulate` | Execute one scenario |
| POST | `/api/v1/ensemble` | Run a seeded parameter-range ensemble |
| POST | `/api/v1/sensitivity` | Run one-at-a-time sensitivity analysis |
| POST | `/api/v1/compare` | Compare aligned scenario inputs |

Example simulation request:

```json
{
  "scenario": {
    "name": "Reference scenario",
    "years": 30
  }
}
```

The API returns the same structured report data as the Python package. Validation failures use HTTP 400, over-sized request bodies use 413, unsupported media types use 415, compute saturation uses 429, model arithmetic failures use 422, and unexpected internal failures use 500. Error bodies have an `error.code` and `error.message`.

## Local application safeguards

- Loopback-only binding; no remote deployment mode exists.
- Host and Origin checks; cross-site fetch metadata is rejected.
- Content type must be JSON for POST requests.
- Maximum request body: 1 MiB.
- Maximum concurrent analysis operations: 2.
- Static resource allowlist; no user-controlled filesystem paths are served.
- Restrictive Content Security Policy and standard browser security headers.
- No CORS headers, cookies, login, analytics, telemetry, or outbound requests.

These controls support local single-user operation. They do not make Studio suitable for public exposure. Do not port-forward the port or place the server behind a public proxy. A public multi-user deployment would need a separate architecture for TLS, authentication, authorization, audit, persistence, process management, and threat modelling.

## Build and inspect a wheel

```bash
python -m pip wheel --no-deps --wheel-dir dist .
```

The wheel must contain `pesif/web/index.html`, `pesif/web/app.css`, and `pesif/web/app.js`. The CI workflow builds a wheel and verifies that all three assets are present. It also tests the HTTP workflows on Ubuntu, Windows, and macOS.

## Troubleshooting

- **Port already in use:** choose another port with `pesif serve --port 8787`.
- **Browser did not open:** visit the printed loopback URL manually.
- **Connection refused:** verify that the PESIF terminal process is still running.
- **Host/Origin rejected:** use the exact loopback URL printed by PESIF; do not access it through a proxy, custom hostname, or remote machine.
- **Missing dashboard assets:** reinstall from the built wheel or source package; do not copy the HTML manually outside the package.
- **Analysis request rejected:** check that the JSON matches the documented parameter schema and compute limits.

## Release and hosting boundary

PESIF Studio is deployable as a local application and Python wheel. No PyPI publication, signed release, public URL, cloud deployment, or domain configuration is claimed. Those steps require an explicit registry/hosting decision and appropriate release credentials.
