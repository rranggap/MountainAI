from enum import Enum
from pydantic import BaseModel, Field, ConfigDict

class Recommendation(str, Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"

class DetectedObject(BaseModel):
    model_config = ConfigDict(frozen=True)

    detected: bool
    confidence: float = Field(ge=0.0, le=1.0)

class DetectedObjects(BaseModel):
    model_config = ConfigDict(frozen=True)

    sunrise: DetectedObject
    camping: DetectedObject
    drone: DetectedObject
    waterfall: DetectedObject

    @property
    def has_detection(self) -> bool:
        return any((
            self.sunrise.detected,
            self.camping.detected,
            self.drone.detected,
            self.waterfall.detected,
        ))

class VisionMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    brightness: float = Field(ge=0, description="Average frame brightness")
    contrast: float = Field(ge=0, description="Average frame contrast")
    blur: float = Field(ge=0, description="Average frame blur level")
    saturation: float = Field(ge=0, description="Average frame saturation")
    motion: float = Field(ge=0, description="Average motion intensity")
    noise: float = Field(ge=0, description="Average noise level")
    exposure: float = Field(ge=0, description="Average exposure level")
    wb: float = Field(ge=0, le=1, description="White balance score")
    scene_score: float = Field(description="Overall scene quality score")
    fyp: float = Field(default=0.0, description="FYP score")
    hook: float = Field(default=0.0, description="Hook score")

class VisionResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    objects: DetectedObjects
    metrics: VisionMetrics
    scene_count: int = Field(ge=0)
    transition_count: int = Field(ge=0)
    score: int = Field(ge=0, le=100)
    recommendation: Recommendation
    summary: str = Field(min_length=1, max_length=500)