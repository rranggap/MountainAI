from typing import ClassVar, List
from pydantic import BaseModel, Field, ConfigDict, computed_field

from backend.models.video_metadata import VideoMetadata
from backend.models.vision_result import VisionResult
from backend.models.ocr_result import OCRResult
from backend.models.yolo_result import YOLODetectionResult
from backend.models.audio_result import AudioResult
from backend.models.whisper_result import WhisperResult
from backend.services.vision.clip_service import CLIPResult
from backend.services.vision.blip_service import BLIPResult
from backend.services.vision.highlight_detector import Highlight
from backend.models.analysis_summary import AnalysisSummary
from backend.models.ai_insight import AIInsight
from backend.models.recommendation import Recommendation


class VideoResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    QUALITY_THRESHOLD: ClassVar[int] = 80

    metadata: VideoMetadata = Field(description="Extracted video metadata")
    vision: VisionResult = Field(description="Vision analysis results")
    yolo: YOLODetectionResult = Field(description="YOLO detection results")
    ocr: OCRResult | None = Field(default=None, description="OCR analysis results")
    audio: AudioResult | None = Field(default=None, description="Audio analysis results")
    transcription: WhisperResult | None = Field(default=None, description="Whisper transcription results")
    clip: CLIPResult | None = Field(default=None, description="CLIP semantic analysis results")
    blip: BLIPResult | None = Field(default=None, description="BLIP captioning results")
    highlights: List[Highlight] = Field(default_factory=list, description="Detected video highlights")
    summary: AnalysisSummary | None = Field(default=None, description="Final analysis summary")
    ai_insight: AIInsight | None = Field(default=None, description="AI-generated insight")

    hook_score: int = Field(ge=0, le=100, description="Score for video hook effectiveness")
    engagement_score: int = Field(ge=0, le=100, description="Overall FYP engagement score")
    thumbnail_score: float = Field(default=0.0, description="Quality score for best thumbnail frame")
    recommendations: List[Recommendation] = Field(default_factory=list, description="AI-generated improvement tips")

    @computed_field(return_type=float)
    @property
    def total_score(self) -> float:
        """Average score across all analysis modules."""
        return round(
            (self.hook_score + self.engagement_score + self.vision.metrics.vision_score) / 3,
            2,
        )

    @computed_field(return_type=bool)
    @property
    def is_high_quality(self) -> bool:
        """Return True if the video quality is considered high."""
        return self.total_score >= self.QUALITY_THRESHOLD