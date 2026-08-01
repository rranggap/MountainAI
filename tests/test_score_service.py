import pytest
from unittest.mock import MagicMock
from backend.services.analytics.score_service import ScoreService
from backend.models.vision_result import VisionResult
from backend.models.yolo_result import YOLODetectionResult

def test_score_service_calculations():
    service = ScoreService()
    
    # Mock vision data
    vision = MagicMock()
    vision.objects.sunrise.detected = True
    vision.objects.drone.detected = False
    vision.objects.camping.detected = False
    vision.scene_count = 12
    vision.metrics.brightness = 150
    
    # Test hook score
    # BASE(50) + SUNRISE(15) + SCENE_COUNT(5) + BRIGHTNESS(5) = 75
    hook = service.calculate_hook_score(vision)
    assert hook == 75

    # Test engagement score (simplified)
    yolo = MagicMock()
    yolo.detections = []
    engagement = service.calculate_engagement_score(vision, yolo, None)
    assert isinstance(engagement, int)