# ai-infrastructure-security-lab

A small, opinionated reference stack that demonstrates practical security controls for an LLM-adjacent API service:
- API-key auth (header-based)
- Redis-backed rate limiting
- Structured JSON logging
- Safe defaults (read-only filesystem, no-new-privileges)
- Minimal threat model + hardening notes

This is designed as a portfolio repo for security / platform / forward-deployed roles in AI infrastructure.

## Quickstart

1) Prereqs: Docker + Docker Compose

2) Configure secrets:
```bash
cp .env.example .env
# Edit .env and set strong API_KEYS
```

3) Run:
```bash
docker compose up --build
```

4) Call the API:
```bash
curl -s http://localhost:8000/healthz
curl -s -H "X-API-Key: change-me-super-secret-key" http://localhost:8000/v1/llm/proxy -d '{"prompt":"hello"}' -H "Content-Type: application/json"
```

## Architecture

See `docs/architecture.mmd` (Mermaid). The key trust boundary is the API surface.

## Threat Model (high level)

See `docs/threat_model.md`. Focus areas:
- Credential theft / leakage (API keys)
- Abuse (DoS / brute force)
- Injection and prompt abuse
- Logging of sensitive data
- Supply chain risks (images/deps)

## Hardening checklist (starter)

- Rotate keys (prefer an external secrets manager in real deployments)
- Prefer short-lived tokens + SSO when possible
- Enforce rate limits per key and per IP
- Centralize logs and add alerting on auth failures / spikes
- Add allow-lists / egress controls for any upstream calls
- Add CI security checks (SAST, dependency scanning, container scanning)

## Disclaimer

This is a learning/reference repo. Do not use as-is for production without a full security review.
