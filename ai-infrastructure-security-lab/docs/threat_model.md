# Threat Model (starter)

## Assets
- API keys
- Request data (may include sensitive prompts)
- Availability of the service
- Logs/telemetry (often contains accidental secrets)

## Actors
- External attacker (no auth)
- Abusive authenticated client (has a key)
- Insider (developer/operator)
- Supply-chain attacker (malicious dependency/container)

## Trust boundaries
- Public network edge -> API service
- API service -> Redis
- API service -> any upstream LLM endpoint (placeholder here)

## Primary threats + mitigations

### 1) Stolen credentials / key leakage
Mitigations:
- Don't log API keys (explicitly redacted)
- Rotate keys regularly; prefer short-lived tokens where possible
- Store secrets outside the repo; use env injection

### 2) Abuse / DoS
Mitigations:
- Per-key rate limiting (Redis)
- Add per-IP limiting and WAF in front for real deployments
- Add circuit breaking for upstream dependencies

### 3) Injection / prompt abuse
Mitigations:
- Treat prompts as untrusted input
- Apply allow-lists on tools/actions if calling external systems
- Add safety filters and tracing for tool use

### 4) Sensitive data in logs
Mitigations:
- Structured logging with field allow-listing
- Redact sensitive fields (keys, auth headers)
- Centralize logs with retention controls

### 5) Supply-chain compromise
Mitigations:
- Pin dependency versions
- Use minimal base images
- Add vulnerability scanning in CI (Trivy/Grype)
