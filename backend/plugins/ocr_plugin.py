import logging
from backend.events.event_bus import EventBus
from backend.events.event_handler import EventHandler
from backend.events.events import VisionCompletedEvent, OCRCompletedEvent, AnalysisFailedEvent
from backend.plugins.base_plugin import BasePlugin
from backend.services.ocr_service import OCRService

logger = logging.getLogger(__name__)

class OCRPlugin(BasePlugin, EventHandler[VisionCompletedEvent]):
    def __init__(self, ocr_service: OCRService, event_bus: EventBus):
        self.ocr_service = ocr_service
        self.event_bus = event_bus

    def register(self, event_bus: EventBus):
        event_bus.subscribe(VisionCompletedEvent, self)

    def handle(self, event: VisionCompletedEvent):
        try:
            logger.info("OCRPlugin: Running OCR for %s", event.video_path.name)
            ocr_result = self.ocr_service.detect(event.vision_result.get_frame_paths())
            self.event_bus.publish(OCRCompletedEvent(
                job_id=event.job_id,
                video_path=event.video_path,
                ocr_result=ocr_result
            ))
        except Exception as e:
            logger.exception("OCRPlugin: Error processing VisionCompletedEvent for job %s", event.job_id)
            self.event_bus.publish(AnalysisFailedEvent(
                job_id=event.job_id,
                video_path=event.video_path,
                error_message=str(e)
            ))