from dataclasses import dataclass
from pathlib import Path
import time
import mimetypes
from typing import Final

import google.generativeai as genai
from google.generativeai.types import File

from backend.exceptions import gemini
from backend.logging_config import logger

__all__ = ["GeminiClient", "AnalysisResult"]

DEFAULT_TIMEOUT: Final = 300.0
DEFAULT_POLL_INTERVAL: Final = 3.0
DEFAULT_MIME: Final = "video/mp4"
PROCESSING_STATE: Final = "PROCESSING"
FAILED_STATE: Final = "FAILED"

@dataclass
class AnalysisResult:
    text: str
    duration: float
    model: str
    token_usage: int | None = None

class GeminiClient:
    """
    Low-level client for Gemini API operations.
    """

    def __init__(self, api_key: str, timeout: float = DEFAULT_TIMEOUT, poll_interval: float = DEFAULT_POLL_INTERVAL):
        if not api_key.strip():
            raise gemini.InvalidApiKeyError("API key cannot be empty.")
        genai.configure(api_key=api_key)
        self.timeout = timeout
        self.poll_interval = poll_interval

    def upload_video(self, path: str | Path, mime_type: str | None = None) -> File:
        """Upload video file to Gemini."""
        path = Path(path)
        if mime_type is None:
            mime_type, _ = mimetypes.guess_type(path)
            if mime_type is None:
                mime_type = DEFAULT_MIME

        try:
            file_size = path.stat().st_size / (1024 * 1024)
        except OSError as e:
            logger.error("Failed to access file: %s", e)
            raise

        logger.info("Uploading video: %s (size=%.2f MB, mime=%s)", path, file_size, mime_type)
        
        start = time.perf_counter()
        uploaded = genai.upload_file(str(path), mime_type=mime_type)
        logger.info("Upload finished in %.2fs", time.perf_counter() - start)
        
        if uploaded.state.name == FAILED_STATE:
            raise gemini.UploadFailedError("Video upload failed.")
        return uploaded

    def wait_for_processing(self, uploaded: File) -> File:
        """Wait for video processing to complete."""
        logger.info("Waiting for video processing...")
        start = time.monotonic()
        while uploaded.state.name == PROCESSING_STATE:
            if time.monotonic() - start > self.timeout:
                raise gemini.ProcessingTimeoutError("Video processing timed out.")
            time.sleep(self.poll_interval)
            uploaded = genai.get_file(uploaded.name)

        logger.info("Processing completed.")
        if uploaded.state.name == FAILED_STATE:
            raise gemini.UploadFailedError("Video processing failed.")
        return uploaded

    def generate_content(
        self, 
        *, 
        model: genai.GenerativeModel, 
        prompt: str, 
        uploaded: File
    ) -> AnalysisResult:
        """Generate analysis from uploaded video."""
        logger.info("Generating using model %s", model.model_name)
        start = time.perf_counter()
        try:
            response = model.generate_content([prompt, uploaded])
        except gemini.GeminiError as exc:
            logger.error("%s", exc)
            raise
        except Exception:
            logger.exception("Unexpected error")
            raise

        duration = time.perf_counter() - start
        logger.info("Generation finished in %.2fs", duration)
        
        if response is None or not getattr(response, "text", None):
            raise gemini.EmptyResponseError("Gemini returned empty response.")
            
        return AnalysisResult(
            text=response.text,
            duration=duration,
            model=model.model_name,
            token_usage=getattr(response.usage_metadata, "total_token_count", None)
        )