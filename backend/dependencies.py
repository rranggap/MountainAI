from backend.services.trend_hunter_service import TrendHunterService
from backend.services.analytics.analytics_service import AnalyticsService
from backend.services.analytics.score_service import ScoreService
from backend.services.ai_orchestrator import AIOrchestrator
from backend.services.memory_service import MemoryService
from backend.services.video_analyzer_service import VideoAnalyzerService
from backend.services.video_edit_service import VideoEditService
from backend.services.mountain_guide_service import MountainGuideService

trend_hunter = None
score_service = None
analytics_service = None
ai_orchestrator = None
memory_service = None
video_analyzer_service = None
video_edit_service = None
mountain_guide_service = None

def get_trend_hunter():
    global trend_hunter
    if trend_hunter is None:
        trend_hunter = TrendHunterService()
    return trend_hunter

def get_analytics_service():
    global analytics_service
    if analytics_service is None:
        global score_service
        if score_service is None:
            score_service = ScoreService()
        analytics_service = AnalyticsService(score_service=score_service)
    return analytics_service

def get_ai_orchestrator():
    global ai_orchestrator
    if ai_orchestrator is None:
        ai_orchestrator = AIOrchestrator()
    return ai_orchestrator

def get_memory_service():
    global memory_service
    if memory_service is None:
        memory_service = MemoryService()
    return memory_service

def get_video_analyzer_service():
    global video_analyzer_service
    if video_analyzer_service is None:
        video_analyzer_service = VideoAnalyzerService()
    return video_analyzer_service

def get_video_edit_service():
    global video_edit_service
    if video_edit_service is None:
        video_edit_service = VideoEditService()
    return video_edit_service

def get_mountain_guide_service():
    global mountain_guide_service
    if mountain_guide_service is None:
        mountain_guide_service = MountainGuideService()
    return mountain_guide_service
