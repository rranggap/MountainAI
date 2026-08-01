from dataclasses import dataclass, field
from typing import Any, Dict
from backend.models.video_result import VideoResult
from enum import StrEnum

class ResultKey(StrEnum):
    METADATA = "metadata"
    VISION = "vision"
    YOLO = "yolo"
    OCR = "ocr"
    COLOR = "color"
    MOTION = "motion"
    AUDIO = "audio"
    FACE = "face"
    SCENE = "scene"

@dataclass
class ProgressContext:
    value: float = 0.0
    message: str = ""
    completed_steps: int = 0
    total_steps: int = 0

@dataclass
class ResultStore:
    results: Dict[ResultKey, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    final_result: VideoResult | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

@dataclass
class StateContext:
    state: Any = None
    failure_reason: Any = None
    started_at: float = 0.0
    finished_at: float | None = None