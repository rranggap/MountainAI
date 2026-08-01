import logging
from backend.services.pipeline.internal.pipeline_context import PipelineContext, PipelineStopReason
from backend.services.pipeline.internal.pipeline_step import PipelineStep
from backend.services.metadata import VideoMetadataExtractor
from backend.services.vision.video_analyzer import VideoAnalyzer
from backend.services.vision.yolo_service import YOLOService
from backend.services.ocr_service import OCRService
from backend.services.analytics.score_service import ScoreService
from backend.services.cache.cache_service import CacheService
from backend.services.cache.hash_service import HashService
from backend.repositories.analysis_repository import AnalysisRepository
from backend.models.video_result import VideoResult
from backend.services.recommendation.engine import RecommendationEngine

logger = logging.getLogger(__name__)

class LoggedPipelineStep(PipelineStep):
    step_name = ""
    def process(self, context: PipelineContext) -> PipelineContext:
        context.check_cancelled()
        context.enter_step(self.step_name)
        try:
            return self.run(context)
        except Exception as e:
            context.add_error(str(e))
            logger.exception("[%s] [%s] Failed", context.analysis_id, self.step_name)
            raise
        finally:
            context.leave_step()

class HashVideoStep(LoggedPipelineStep):
    step_name = "HashVideoStep"
    def __init__(self, hash_service: HashService):
        self.hash_service = hash_service
    def run(self, context: PipelineContext) -> PipelineContext:
        context.video_hash = self.hash_service.get_video_hash(context.video_path)
        logger.debug("[%s] Video hashed: %s", context.analysis_id, context.video_hash)
        return context

class CacheCheckStep(LoggedPipelineStep):
    step_name = "CacheCheckStep"
    def __init__(self, cache_service: CacheService):
        self.cache_service = cache_service
    def run(self, context: PipelineContext) -> PipelineContext:
        if context.video_hash and (cached := self.cache_service.get(context.video_hash)):
            context.cache_hit = True
            context.stop(PipelineStopReason.CACHE, cached)
            logger.info("[%s] [CacheCheckStep] Cache hit", context.analysis_id)
        else:
            logger.debug("[%s] [CacheCheckStep] Cache miss", context.analysis_id)
        return context

class MetadataStep(LoggedPipelineStep):
    step_name = "MetadataStep"
    def __init__(self, metadata_service: VideoMetadataExtractor):
        self.metadata_service = metadata_service
    def run(self, context: PipelineContext) -> PipelineContext:
        if not context.video_path.exists():
            raise FileNotFoundError(f"Video not found: {context.video_path}")
        logger.info("[%s] [MetadataStep] Extracting metadata", context.analysis_id)
        context.set_metadata(self.metadata_service.extract(context.video_path))
        return context

class VisionStep(LoggedPipelineStep):
    step_name = "VisionStep"
    def __init__(self, vision_analyzer: VideoAnalyzer):
        self.vision_analyzer = vision_analyzer
    def run(self, context: PipelineContext) -> PipelineContext:
        context.require_metadata()
        logger.info("[%s] [VisionStep] Analyzing vision", context.analysis_id)
        context.set_vision(self.vision_analyzer.analyze(context.video_path))
        return context

class YOLOStep(LoggedPipelineStep):
    step_name = "YOLOStep"
    def __init__(self, yolo_service: YOLOService):
        self.yolo_service = yolo_service
    def run(self, context: PipelineContext) -> PipelineContext:
        context.require_vision()
        logger.info("[%s] [YOLOStep] Running detection", context.analysis_id)
        context.set_yolo(self.yolo_service.detect(context.video_path))
        return context

class OCRStep(LoggedPipelineStep):
    step_name = "OCRStep"
    def __init__(self, ocr_service: OCRService):
        self.ocr_service = ocr_service
    def run(self, context: PipelineContext) -> PipelineContext:
        context.require_vision()
        logger.info("[%s] [OCRStep] Running OCR", context.analysis_id)
        context.set_ocr(self.ocr_service.detect(context.vision_result.get_frame_paths()))
        return context

class ScoreStep(LoggedPipelineStep):
    step_name = "ScoreStep"
    def __init__(self, score_service: ScoreService):
        self.score_service = score_service
    def run(self, context: PipelineContext) -> PipelineContext:
        context.require_vision()
        context.require_yolo()
        context.require_ocr()
        logger.info("[%s] [ScoreStep] Calculating scores", context.analysis_id)
        hook = self.score_service.calculate_hook_score(context.vision_result)
        engagement = self.score_service.calculate_engagement_score(context.vision_result, context.yolo_result, context.ocr_result)
        context.finish(VideoResult(
            metadata=context.metadata, vision=context.vision_result, yolo=context.yolo_result,
            ocr=context.ocr_result, hook_score=hook, engagement_score=engagement,
        ))
        return context

class CacheSaveStep(LoggedPipelineStep):
    step_name = "CacheSaveStep"
    def __init__(self, cache_service: CacheService):
        self.cache_service = cache_service
    def run(self, context: PipelineContext) -> PipelineContext:
        if context.final_result and not context.cache_hit and context.video_hash:
            self.cache_service.save(context.video_hash, context.final_result)
            logger.info("[%s] Analysis result cached for %s", context.analysis_id, context.video_path.name)
        return context

class AIInsightStep(LoggedPipelineStep):
    step_name = "AIInsightStep"
    def __init__(self, recommendation_engine: RecommendationEngine):
        self.recommendation_engine = recommendation_engine
    def run(self, context: PipelineContext) -> PipelineContext:
        context.require_result()
        logger.info("[%s] Generating recommendations for %s", context.analysis_id, context.video_path.name)
        recommendations, insight = self.recommendation_engine.generate(context.final_result)
        context.update_result(context.final_result.model_copy(
            update={"ai_insight": insight, "recommendations": recommendations}
        ))
        return context

class RepositorySaveStep(LoggedPipelineStep):
    step_name = "RepositorySaveStep"
    def __init__(self, analysis_repository: AnalysisRepository):
        self.analysis_repository = analysis_repository
    def run(self, context: PipelineContext) -> PipelineContext:
        if context.final_result:
            logger.info("[%s] [RepositorySaveStep] Saving analysis", context.analysis_id)
            self.analysis_repository.save(context.final_result)
        return context
