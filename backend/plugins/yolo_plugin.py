import logging
from backend.events.event_bus import EventBus
from backend.events.event_handler import EventHandler
from backend.events.events import VisionCompletedEvent, YOLOCompletedEvent, AnalysisFailedEvent
from backend.plugins.base_plugin import BasePlugin
from backend.services.vision.yolo_service import YOLOService

logger = logging.getLogger(__name__)

class YOLOPlugin(BasePlugin, EventHandler[VisionCompletedEvent]):
    def __init__(self, yolo_service: YOLOService, event_bus: EventBus):
        self.yolo_service = yolo_service
        self.event_bus = event_bus

    def register(self, event_bus: EventBus):
        event_bus.subscribe(VisionCompletedEvent, self)

    def handle(self, event: VisionCompletedEvent):
        try:
            logger.info("YOLOPlugin: Running YOLO detection for %s", event.video_path.name)
            yolo_result = self.yolo_service.detect(event.video_path)
            self.event_bus.publish(YOLOCompletedEvent(
                job_id=event.job_id,
                video_path=event.video_path,
                yolo_result=yolo_result
            ))
        except Exception as e:
            logger.exception("YOLOPlugin: Error processing VisionCompletedEvent for job %s", event.job_id)
            self.event_bus.publish(AnalysisFailedEvent(
                job_id=event.job_id,
                video_path=event.video_path,
                error_message=str(e)
            ))