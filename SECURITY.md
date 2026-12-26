# Security policy

## Supported version

Security fixes are applied to the latest version on the default branch.

## Reporting a vulnerability

Do not publish credentials, private scenario inputs, or exploit details in a public issue. Use GitHub's private vulnerability reporting for this repository when available. Otherwise, contact the repository owner through a private channel and include the affected version, impact, and minimal reproduction steps.

## Data handling

The simulation engine does not make outbound network requests. Scenario files and generated reports remain on the machine unless the user explicitly shares them.

PESIF Studio is a **single-user local application**, not a public web service:
- It binds only to a loopback IP address and refuses non-loopback binding.
- The browser API is same-origin. The server validates Host and Origin headers and rejects cross-site fetch metadata.
- JSON request bodies are limited to 1 MiB and analysis concurrency is bounded.
- Static files are served from a fixed allowlist. Security headers include a restrictive Content Security Policy, frame denial, MIME sniffing protection, and a no-referrer policy.
- No login, multi-user permissions, TLS termination, reverse-proxy support, remote hosting, database, telemetry, or cloud integration is provided.

Do not port-forward the Studio port, expose it through a reverse proxy, or use it across an untrusted network. Do not place credentials or private datasets in scenario files. Review reports before sharing, since they contain user-provided scenario values.
