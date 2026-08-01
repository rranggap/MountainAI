import logging
from typing import List, Dict
from pydantic import BaseModel

class WhisperResult(BaseModel):
    text: str
    segments: List[Dict]
    summary: str | None = None
    sentiment: str | None = None
    keywords: List[str] = []

class WhisperService:
    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self.logger = logging.getLogger(__name__)

    def transcribe(self, audio_path: str) -> WhisperResult:
        """
        Transkripsi audio menggunakan Whisper.
        """
        self.logger.info("Transcribing audio with Whisper model: %s", self.model_size)
        
        # Mock implementation
        return WhisperResult(
            text="Halo semuanya, selamat datang di video camping hari ini.",
            segments=[{"start": 0, "end": 5, "text": "Halo semuanya"}],
            summary="Video tentang pengalaman camping.",
            sentiment="positive",
            keywords=["camping", "alam", "outdoor"]
        )