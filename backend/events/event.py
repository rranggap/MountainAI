from dataclasses import dataclass, field
from datetime import datetime, UTC
from pathlib import Path
import uuid

@dataclass(slots=True)
class Event:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))

@dataclass(slots=True)
class AnalysisEvent(Event):
    job_id: str = ""
    video_path: Path = field(default_factory=Path)
