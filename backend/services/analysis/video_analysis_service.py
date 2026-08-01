from __future__ import annotations
import uuid
from pathlib import Path
from typing import Final, TYPE_CHECKING
from backend.logging_config import logger
from backend.services.pipeline.analysis_pipeline import AnalysisPipeline
from backend.services.pipeline.internal.pipeline_context import PipelineContext
from backend.models.video_result import VideoResult

if TYPE_CHECKING:
    from backend.services.metadata import VideoMetadataExtractor
    from backend.services.vision.video_analyzer import VideoAnalyzer
    from backend.services.vision.yolo_service import YOLOService
    from backend.services.ocr_service import OCRService
    from backend.services.analytics.score_service import ScoreService
    from backend.services.cache.cache_service import CacheService

class VideoAnalysisService:
    __slots__ = ("pipeline",)

    SUPPORTED_EXTENSIONS: Final = frozenset({".mp4", ".mov", ".avi", ".mkv"})

    def __init__(self, pipeline: AnalysisPipeline):
        self.pipeline = pipeline

    def analyze(self, video_path: str | Path) -> VideoResult:
        """Analyze a video and return full analysis results."""
        video = Path(video_path)
        self._validate_video(video)

        # Generate a unique analysis ID
        analysis_id = str(uuid.uuid4())

        context = PipelineContext(analysis_id=analysis_id, video_path=video)
        return self.pipeline.run(context)

    def _validate_video(self, video: Path) -> None:
        if not video.exists():
            raise FileNotFoundError(video)
        if not video.is_file():
            raise ValueError(f"Not a file: {video}")
        if video.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported format: {video.suffix}")
