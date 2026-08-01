"""Health check endpoint for container orchestration & monitoring."""

import logging
import os
import time

import requests
from fastapi import APIRouter
from sqlalchemy import text

from backend.database.database import engine

router = APIRouter(tags=["Health"])
logger = logging.getLogger("mountain_ai")

_START_TIME = time.time()


def _check_db() -> dict:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}


def _check_ollama() -> dict:
    url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    try:
        r = requests.get(url, timeout=3)
        return {"status": "ok" if r.ok else "degraded"}
    except Exception:
        return {"status": "unreachable"}


@router.get("/health")
def health():
    """Liveness probe — always returns 200 if app is running."""
    return {"status": "ok", "uptime_s": round(time.time() - _START_TIME)}


@router.get("/health/ready")
def readiness():
    """Readiness probe — checks all dependencies."""
    db = _check_db()
    ollama = _check_ollama()

    all_ok = db["status"] == "ok"
    return {
        "status": "ready" if all_ok else "degraded",
        "checks": {
            "database": db,
            "ollama": ollama,
        },
        "uptime_s": round(time.time() - _START_TIME),
    }