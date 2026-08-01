import pytest
from backend.plugins.vision.yolo_detector import YoloDetector
from backend.plugins.speech.whisper_transcriber import WhisperTranscriber

def test_yolo_detector():
    detector = YoloDetector()
    assert detector.get_name() == "yolo_detector"
    result = detector.execute(None)
    assert "tenda" in result

def test_whisper_transcriber():
    transcriber = WhisperTranscriber()
    assert transcriber.get_name() == "whisper_transcriber"
    result = transcriber.execute("test.mp3")
    assert len(result) > 0