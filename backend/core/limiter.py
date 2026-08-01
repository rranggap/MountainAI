import os
from slowapi import Limiter
from slowapi.util import get_remote_address

import redis

# Initialize Limiter using Redis as storage backend
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# Test if Redis is available, otherwise fall back to memory
storage_uri = "memory://"
if REDIS_URL.startswith("redis://") or REDIS_URL.startswith("rediss://"):
    try:
        # Check connection to Redis using a 1-second timeout
        client = redis.from_url(REDIS_URL, socket_connect_timeout=1.0)
        client.ping()
        # If ping succeeds, format the storage URI
        if "localhost" in REDIS_URL or "127.0.0.1" in REDIS_URL:
            storage_uri = "redis://localhost:6379/1"
        else:
            if REDIS_URL.endswith("/0") or REDIS_URL.endswith("/2"):
                storage_uri = REDIS_URL.rsplit("/", 1)[0] + "/1"
            elif "/" not in REDIS_URL.replace("://", ""):
                storage_uri = f"{REDIS_URL}/1"
            else:
                storage_uri = REDIS_URL
    except Exception:
        # Fall back to memory storage if Redis is down or unavailable
        storage_uri = "memory://"
else:
    storage_uri = REDIS_URL

from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=storage_uri,
)

def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Custom handler for RateLimitExceeded exception to return standard detail format."""
    return JSONResponse(
        status_code=429,
        content={"detail": f"Rate limit exceeded: {exc.detail}"}
    )
