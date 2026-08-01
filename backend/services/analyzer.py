from backend.services.gemini_analyzer import GeminiAnalyzer


def analyze_video(api_key: str, video_path: str) -> str:
    """
    Wrapper to analyze video using GeminiAnalyzer.
    """
    return GeminiAnalyzer(api_key).analyze_video(video_path)