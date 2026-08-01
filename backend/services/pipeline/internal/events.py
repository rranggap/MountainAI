from dataclasses import dataclass
from time import monotonic
from backend.events.event_bus import EventBus

@dataclass(frozen=True, slots=True)
class PipelineEvent:
    analysis_id: str
    created_at: float
    step: str
    message: str
    level: str = "info"
    duration: float | None = None

def log_pipeline_event(analysis_id: str, message: str, level: str = "info", duration: float | None = None, step: str | None = None):
    EventBus.publish("pipeline.event", PipelineEvent(
        analysis_id=analysis_id,
        created_at=monotonic(),
        step=step or "",
        message=message,
        level=level,
        duration=duration
    ))