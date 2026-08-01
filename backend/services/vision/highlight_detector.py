import logging
from typing import List, Dict
from pydantic import BaseModel

class Highlight(BaseModel):
    start_time: float
    end_time: float
    score: float
    description: str

class HighlightDetector:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def detect(self, video_path: str) -> List[Highlight]:
        """
        Mendeteksi momen highlight dalam video.
        """
        self.logger.info("Detecting highlights in video: %s", video_path)
        
        # Mock implementation
        return [
            Highlight(start_time=10.5, end_time=15.2, score=0.95, description="Aksi utama camping"),
            Highlight(start_time=45.0, end_time=50.0, score=0.88, description="Pemandangan sunset")
        ]