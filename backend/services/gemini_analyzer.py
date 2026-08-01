from pathlib import Path

import google.generativeai as genai

from backend.constants.gemini import GEMINI_15_PRO
from backend.exceptions import gemini
from backend.logging_config import logger
from backend.prompts.video_analysis import VIDEO_ANALYSIS_PROMPT
from backend.services.gemini_client import GeminiClient

__all__ = ["GeminiAnalyzer"]

class GeminiAnalyzer:
    """
    Service to analyze videos using Gemini API.
    """

    DEFAULT_MODEL: str = GEMINI_15_PRO

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        timeout: float = 300.0,
        poll_interval: float = 3.0,
    ):
        self.client = GeminiClient(api_key, timeout=timeout, poll_interval=poll_interval)
        self.model = genai.GenerativeModel(model)

    def analyze_video(self, video_path: str, mime_type: str | None = None) -> str:
        """
        Upload video to Gemini and return analysis result.
        """
        if not Path(video_path).is_file():
            raise FileNotFoundError(f"File not found: {video_path}")

        try:
            uploaded = self.client.upload_video(video_path, mime_type)
            uploaded = self.client.wait_for_processing(uploaded)
            result = self.client.generate_content(
                model=self.model, 
                prompt=VIDEO_ANALYSIS_PROMPT, 
                uploaded=uploaded
            )
            return result.text
        except gemini.GeminiError:
            logger.exception("Gemini error")
            raise
        except Exception:
            logger.exception("Unexpected error")
            raise