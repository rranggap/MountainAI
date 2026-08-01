import logging
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api.dashboard import router as dashboard_router
from backend.api.health import router as health_router
from backend.api import (
    planner, video, video_edit, project, history, template,
    analytics, trend, transcribe, config, mountain_guide,
)
from backend.api.routers.auth import router as auth_router
from backend.ai.bootstrap import bootstrap
from backend.middleware import register_middleware
from backend.events.event_bus import EventBus
from backend.services.pipeline.pipeline_bootstrap import bootstrap_pipeline
from backend.core.limiter import limiter, RateLimitExceeded, rate_limit_exceeded_handler

logger = logging.getLogger(__name__)

ALLOWED_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:8501").split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    bootstrap()
    bootstrap_pipeline()
    yield
    EventBus.shutdown(wait=True)


app = FastAPI(
    title="MountainAI Studio",
    lifespan=lifespan,
    docs_url="/docs" if os.getenv("DEBUG", "").lower() == "true" else None,
    redoc_url=None,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

register_middleware(app)

# Ensure outputs directory exists
import os
os.makedirs("outputs/edited", exist_ok=True)
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

app.include_router(planner.router)
app.include_router(video.router)
app.include_router(video_edit.router)
app.include_router(mountain_guide.router)
app.include_router(project.router)
app.include_router(history.router)
app.include_router(template.router)
app.include_router(analytics.router)
app.include_router(trend.router)
app.include_router(transcribe.router)
app.include_router(config.router)
app.include_router(dashboard_router)
app.include_router(health_router)
app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])

@app.get("/")
def home():
    return {"status": "MountainAI Backend Aktif"}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run(app, host=host, port=port)
