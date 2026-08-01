import pytest
from backend.services.video_analyzer_service import VideoAnalyzerService
from backend.services.ai_coach_service import AICoachService
from backend.models.video_analysis import VideoAnalysis

from unittest.mock import MagicMock

def test_video_analyzer_service():
    service = VideoAnalyzerService()
    # Mocking path for test
    service.analyze = MagicMock(
        return_value=VideoAnalysis(
            gunung="Sindoro",
            cuaca="Cerah",
            sunrise=True,
            camping=True,
            api_unggun=False,
            drone=True,
            air_terjun=False
        )
    )
    analysis = service.analyze("dummy.mp4")
    assert isinstance(analysis, VideoAnalysis)
    assert analysis.gunung == "Sindoro"

def test_ai_coach_service():
    service = AICoachService()
    analysis = VideoAnalysis(gunung="Sindoro", cuaca="Cerah", sunrise=True, camping=True, api_unggun=False, drone=True, air_terjun=False)
    feedback = service.evaluate(analysis)
    assert feedback.total_score == 86
    assert len(feedback.saran) > 0

def test_video_edit_service():
    from backend.services.video_edit_service import VideoEditService
    
    service = VideoEditService()
    
    # Mock LLM response
    mock_json = """
    [
      {
        "type": "brightness",
        "priority": "medium",
        "reason": "Test brightness adjustment",
        "params": {"value": "0.1"},
        "description": "Increase brightness"
      }
    ]
    """
    
    from unittest.mock import patch
    with patch("backend.services.video_edit_service.generate_with_ollama", return_value=mock_json):
        recs = service.get_recommendations({"metadata": {}, "vision": {}})
        assert len(recs["recommendations"]) == 1
        assert recs["recommendations"][0]["type"] == "brightness"
        assert recs["recommendations"][0]["params"]["value"] == "0.1"

    # Mock ffmpeg run and test auto_edit
    with patch("backend.services.video_edit_service.generate_with_ollama", return_value=mock_json), \
         patch.object(service, "_run_ffmpeg") as mock_ffmpeg, \
         patch("pathlib.Path.is_file", return_value=True):
        
        result = service.auto_edit("dummy.mp4", {"metadata": {}, "vision": {}})
        assert result["success"] is True
        assert "brightness" in result["output_filename"] or "edited_" in result["output_filename"]
        assert len(result["operations"]) == 1
        assert "Brightness: +0.10" in result["operations"]
        mock_ffmpeg.assert_called_once()

def test_mountain_guide_service():
    from backend.services.mountain_guide_service import MountainGuideService
    
    service = MountainGuideService()
    
    mock_json = """
    {
      "basic_info": {
        "altitude": "3726 mdpl",
        "location": "Lombok, Indonesia",
        "difficulty": "Sulit",
        "best_time": "Juli - Agustus"
      },
      "transportation": {
        "options": [
          {
            "mode": "Pesawat + Mobil",
            "route": "Jakarta ke Lombok, lanjut mobil ke Sembalun",
            "duration": "6 jam",
            "estimated_cost": "Rp 2.000.000"
          }
        ],
        "recommendation": "Gunakan pesawat ke LOP lalu sewa mobil."
      },
      "registration": {
        "procedure": "Registrasi online melalui e-Rinjani",
        "cost": "Rp 150.000"
      },
      "basecamp_facilities": {
        "lodging": "Homestay Sembalun",
        "food_water": "Warung makan melimpah"
      },
      "preparation": {
        "physical": "Jogging 5km 3x seminggu",
        "mental": "Kesiapan menghadapi angin kencang",
        "essential_gear": ["Jaket Gunung", "Sepatu Hiking"]
      },
      "budget_estimation": {
        "total": "Rp 3.500.000",
        "notes": "Belum termasuk tiket pesawat"
      }
    }
    """
    
    from unittest.mock import patch
    with patch("backend.services.mountain_guide_service.generate_with_ollama", return_value=mock_json):
        res = service.generate_guide("Rinjani", "Jakarta", "Campuran")
        assert res["basic_info"]["altitude"] == "3726 mdpl"
        assert res["registration"]["cost"] == "Rp 150.000"
        assert len(res["preparation"]["essential_gear"]) == 2
        assert res["preparation"]["essential_gear"][0] == "Jaket Gunung"

def test_video_analyzer_service_with_ai():
    service = VideoAnalyzerService()
    
    mock_json = """
    {
      "hook_score": 90,
      "fyp_score": 85,
      "caption": "Mendaki tinggi 🏔️",
      "hook_analysis_2_3s": "Sangat bagus pembukaannya",
      "visual_appeal": "Indah pemandangannya",
      "trimming_recommendation": "Potong bagian akhir",
      "recommendations": ["Tambah teks dinamis"]
    }
    """
    
    from unittest.mock import patch, MagicMock
    from backend.models.yolo_result import YOLODetectionResult
    
    mock_metadata = MagicMock()
    mock_metadata.duration = 10.0
    mock_metadata.resolution = "1920x1080"
    mock_metadata.width = 1920
    mock_metadata.height = 1080
    mock_metadata.fps = 30.0
    mock_metadata.file_size = 10 * 1024 * 1024
    
    mock_yolo = YOLODetectionResult(summary={}, frames=[])
    
    mock_vision = MagicMock()
    mock_vision.score = 80
    mock_vision.recommendations = ["Gunakan filter"]
    mock_vision.model_dump.return_value = {
        "score": 80,
        "recommendations": ["Gunakan filter"],
        "scene_description": "Puncak gunung",
        "dominant_colors": ["#ffffff"],
        "mood": "Cerah"
    }
    
    mock_ocr = MagicMock()
    mock_ocr.summary = ["Adventure"]
    mock_ocr.model_dump.return_value = {
        "summary": ["Adventure"]
    }
    
    with patch("backend.services.video_analyzer_service.MetadataExtractor.extract", return_value=mock_metadata), \
         patch("backend.services.video_analyzer_service.YOLOService.detect", return_value=mock_yolo), \
         patch("backend.services.video_analyzer_service.VisionService.analyze", return_value=mock_vision), \
         patch("backend.services.video_analyzer_service.OCRService.detect", return_value=mock_ocr), \
         patch("backend.services.video_analyzer_service.FrameExtractor.extract_frames", return_value=[]), \
         patch("backend.services.video_analyzer_service.generate_with_ollama", return_value=mock_json), \
         patch("pathlib.Path.is_file", return_value=True):
         
         result = service.analyze("dummy.mp4")
         assert result["analysis"]["hook_score"] == 90
         assert result["analysis"]["fyp_score"] == 85
         assert result["analysis"]["caption"] == "Mendaki tinggi 🏔️"
         assert result["analysis"]["hook_analysis_2_3s"] == "Sangat bagus pembukaannya"
         assert result["analysis"]["visual_appeal"] == "Indah pemandangannya"
         assert result["analysis"]["trimming_recommendation"] == "Potong bagian akhir"
         assert "Tambah teks dinamis" in result["analysis"]["recommendations"]
         assert "Gunakan filter" in result["analysis"]["recommendations"]
