import logging
from typing import Sequence, Final, Literal
from enum import StrEnum
from statistics import mean
from backend.models.vision_result import VisionResult
from backend.models.ocr_result import OCRResult
from backend.models.yolo_result import YOLODetectionResult
from backend.models.video_result import VideoResult

logger = logging.getLogger(__name__)

class ObjectName(StrEnum):
    SUNRISE = "sunrise"
    DRONE = "drone"
    CAMPING = "camping"

from backend.config import score as cfg

class ScoreService:
    def calculate_hook_score(self, vision: VisionResult | None) -> int:
        if not vision:
            logger.warning("Vision data is None")
            return 0

        sunrise = self._has_object(vision, ObjectName.SUNRISE)
        drone = self._has_object(vision, ObjectName.DRONE)
        camping = self._has_object(vision, ObjectName.CAMPING)

        score = float(cfg.BASE_HOOK_SCORE)
        if sunrise: score += cfg.SUNRISE_BONUS
        if drone: score += cfg.DRONE_BONUS
        if camping: score += cfg.CAMPING_BONUS
        if vision.scene_count > cfg.SCENE_COUNT_THRESHOLD: score += cfg.SCENE_COUNT_BONUS
        if vision.metrics.brightness > cfg.BRIGHTNESS_THRESHOLD: score += cfg.BRIGHTNESS_BONUS
        
        final_score = self._clamp_score(score)
        logger.debug(
            "Hook score=%d sunrise=%s drone=%s camping=%s scenes=%d brightness=%.2f",
            final_score, sunrise, drone, camping, vision.scene_count, vision.metrics.brightness
        )
        return final_score

    def calculate_engagement_score(
        self, 
        vision: VisionResult | None, 
        yolo: YOLODetectionResult, 
        ocr_result: OCRResult | None
    ) -> int:
        if not vision: return 0
        
        score = (
            self.calculate_hook_score(vision) * cfg.HOOK_WEIGHT
            + self._calculate_visual_score(vision)
            + self._calculate_editing_score(vision)
            + self._calculate_caption_score(ocr_result)
            + self._calculate_yolo_score(yolo)
        )
        return self._clamp_score(score)

    def _clamp_score(self, score: float) -> int:
        return max(0, min(round(score), cfg.MAX_SCORE))

    def _has_object(self, vision: VisionResult, name: Literal["sunrise", "drone", "camping"]) -> bool:
        obj = getattr(vision.objects, name, None)
        return bool(obj and obj.detected)

    def _calculate_visual_score(self, vision: VisionResult) -> int:
        return cfg.BRIGHTNESS_FYP_BONUS if cfg.BRIGHTNESS_MIN < vision.metrics.brightness < cfg.BRIGHTNESS_MAX else 0

    def _calculate_editing_score(self, vision: VisionResult) -> int:
        return cfg.SCENE_COUNT_FYP_BONUS if vision.scene_count > cfg.SCENE_COUNT_FYP_THRESHOLD else 0

    def _calculate_caption_score(self, ocr_result: OCRResult | None) -> int:
        return cfg.SUBTITLE_BONUS if ocr_result and ocr_result.has_text else 0

    def _calculate_yolo_score(self, yolo: YOLODetectionResult) -> int:
        detected = sum(
            1 for obj in yolo.detections 
            if obj.detected and obj.confidence >= cfg.OBJECT_CONFIDENCE_THRESHOLD
        )
        return cfg.OBJECT_COUNT_BONUS if detected >= cfg.OBJECT_COUNT_THRESHOLD else 0

    def average(self, videos: Sequence[VideoResult]) -> float:
        return mean(video.total_score for video in videos)
