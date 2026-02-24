import os
import time
import json
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel
import redis

APP_ENV = os.getenv("APP_ENV", "dev")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

API_KEYS = [k.strip() for k in os.getenv("API_KEYS", "").split(",") if k.strip()]
if not API_KEYS:
    # In dev you can start without keys, but we make it obvious.
    API_KEYS = ["change-me"]

RATE_LIMIT_RPS = int(os.getenv("RATE_LIMIT_RPS", "5"))

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

app = FastAPI(title="AI Infrastructure Security Lab", version="0.1.0")


def log(event: str, **fields):
    # Minimal structured logging. Avoid logging secrets.
    safe_fields = {}
    for k, v in fields.items():
        if k.lower() in {"x_api_key", "authorization", "api_key"}:
            safe_fields[k] = "***redacted***"
        else:
            safe_fields[k] = v
    payload = {"ts": time.time(), "event": event, "env": APP_ENV, **safe_fields}
    print(json.dumps(payload), flush=True)


def require_key(x_api_key: Optional[str]):
    if not x_api_key or x_api_key not in API_KEYS:
        log("auth_failed", reason="missing_or_invalid_key")
        raise HTTPException(status_code=401, detail="Unauthorized")


def rate_limit(key: str, bucket: str):
    # Simple token bucket (per key per second)
    now = int(time.time())
    redis_key = f"rl:{bucket}:{key}:{now}"
    count = r.incr(redis_key)
    if count == 1:
        r.expire(redis_key, 2)
    if count > RATE_LIMIT_RPS:
        log("rate_limited", bucket=bucket, key_id=f"key_{hash(key) % 10000}", count=count)
        raise HTTPException(status_code=429, detail="Rate limit exceeded")


class ProxyRequest(BaseModel):
    prompt: str


@app.middleware("http")
async def request_logging(request: Request, call_next):
    start = time.time()
    try:
        response = await call_next(request)
        duration_ms = int((time.time() - start) * 1000)
        log(
            "request",
            method=request.method,
            path=str(request.url.path),
            status=response.status_code,
            duration_ms=duration_ms,
            client=request.client.host if request.client else None,
        )
        return response
    except Exception as e:
        duration_ms = int((time.time() - start) * 1000)
        log(
            "request_error",
            method=request.method,
            path=str(request.url.path),
            duration_ms=duration_ms,
            error=str(e),
        )
        raise


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.post("/v1/llm/proxy")
def llm_proxy(req: ProxyRequest, x_api_key: Optional[str] = Header(default=None, alias="X-API-Key")):
    require_key(x_api_key)

    # Rate limit by API key and IP-ish bucket (can be expanded behind a reverse proxy)
    rate_limit(x_api_key, bucket="apikey")

    # Placeholder "LLM call" - do not leak prompt to logs by default.
    # In production you'd integrate with an upstream and implement allow-listing / egress controls.
    response_text = f"echo: {req.prompt[:200]}"

    return {"id": "demo", "output": response_text}
