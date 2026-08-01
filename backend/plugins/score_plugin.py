import logging
from backend.events.event_bus import EventBus
from backend.events.event_handler import EventHandler
from backend.events.events import YOLOCompletedEvent, OCRCompletedEvent, ScoreCompletedEvent, AnalysisFailedEvent
from backend.plugins.base_plugin import BasePlugin
from backend.services.analytics.score_service import ScoreService
from backend.models.vision_result import VisionResult # Need to get vision result from somewhere

logger = logging.getLogger(__name__)

class ScorePlugin(BasePlugin, EventHandler[YOLOCompletedEvent], EventHandler[OCRCompletedEvent]):
    def __init__(self, score_service: ScoreService, event_bus: EventBus):
        self.score_service = score_service
        self.event_bus = event_bus
        self._yolo_results = {} # Store YOLO results temporarily
        self._ocr_results = {}  # Store OCR results temporarily
        self._vision_results = {} # Store Vision results temporarily

    def register(self, event_bus: EventBus):
        event_bus.subscribe(YOLOCompletedEvent, self)
        event_bus.subscribe(OCRCompletedEvent, self)
        # Need to subscribe to VisionCompletedEvent to get vision_result
        # For now, assuming VisionCompletedEvent is handled elsewhere and results are passed

    def handle(self, event: YOLOCompletedEvent | OCRCompletedEvent):
        if isinstance(event, YOLOCompletedEvent):
            self._yolo_results[event.job_id] = event.yolo_result
        elif isinstance(event, OCRCompletedEvent):
            self._ocr_results[event.job_id] = event.ocr_result
        
        # Check if both YOLO and OCR results are available for this job
        if event.job_id in self._yolo_results and event.job_id in self._ocr_results:
            # This is a simplification. In a real system, you'd need to ensure
            # the VisionResult is also available or passed along.
            # For now, we'll assume a VisionResult is available from a previous step.
            # This part needs refinement based on how VisionCompletedEvent is handled.
            vision_result = VisionResult() # Placeholder, needs actual data
            
            try:
                logger.info("ScorePlugin: Calculating scores for %s", event.video_path.name)
                hook_score = self.score_service.calculate_hook_score(vision_result)
                engagement_score = self.score_service.calculate_engagement_score(
                    vision_result, self._yolo_results[event.job_id], self._ocr_results[event.job_id]
                )
                self.event_bus.publish(ScoreCompletedEvent(
                    job_id=event.job_id,
                    video_path=event.video_path,
                    hook_score=hook_score,
                    engagement_score=engagement_score
                ))
                # Clean up temporary results
                del self._yolo_results[event.job_id]
                del self._ocr_results[event.job_id]
            except Exception as e:
                logger.exception("ScorePlugin: Error processing results for job %s", event.job_id)
                self.event_bus.publish(AnalysisFailedEvent(
                    job_id=event.job_id,
                    video_path=event.video_path,
                    error_message=str(e)
                ))