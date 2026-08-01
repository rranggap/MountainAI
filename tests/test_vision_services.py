import pytest
import numpy as np
import cv2
from backend.services.vision.color_analyzer import ColorAnalyzer
from backend.services.vision.scene_detector import SceneDetector

def test_color_analyzer_caching():
    analyzer = ColorAnalyzer()
    hsv = np.zeros((360, 640, 3), dtype=np.uint8).tobytes()
    res1 = analyzer.get_hsv_hist(hsv)
    res2 = analyzer.get_hsv_hist(hsv)
    assert np.array_equal(res1, res2)

def test_scene_detector_caching():
    detector = SceneDetector()
    gray = np.zeros((360, 640), dtype=np.uint8).tobytes()
    res1 = detector.get_edge_hist(gray)
    res2 = detector.get_edge_hist(gray)
    assert np.array_equal(res1, res2)