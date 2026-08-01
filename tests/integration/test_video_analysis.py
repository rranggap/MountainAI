import pytest
from pathlib import Path
from backend.services.analysis.video_analysis_service import VideoAnalysisService

def test_full_analysis_pipeline():
    # Assuming a sample video exists for testing
    video_path = Path("tests/sample.mp4")
    if not video_path.exists():
        pytest.skip("Sample video not found")
        
    service = VideoAnalysisService()
    result = service.analyze(video_path)
    
    assert result.metadata is not None
    assert result.vision is not None
    assert result.yolo is not None
    assert result.hook_score >= 0
    assert result.engagement_score >= 0
    assert result.total_score >= 0