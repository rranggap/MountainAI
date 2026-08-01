from dataclasses import dataclass

@dataclass(slots=True, frozen=True)
class BoundingBox:
    x1: int
    y1: int
    x2: int
    y2: int

@dataclass(slots=True, frozen=True)
class Detection:
    id: int | None
    name: str
    confidence: float
    bbox: BoundingBox

@dataclass(slots=True, frozen=True)
class BestFrame:
    frame: str
    timestamp: float
    confidence: float

@dataclass(slots=True, frozen=True)
class FrameDetection:
    timestamp: float
    objects: list[Detection]

@dataclass(slots=True, frozen=True)
class ObjectSummary:
    count: int
    avg_confidence: float
    max_confidence: float
    best_frame: BestFrame | None

@dataclass(slots=True, frozen=True)
class YOLODetectionResult:
    summary: dict[str, ObjectSummary]
    frames: list[FrameDetection]
