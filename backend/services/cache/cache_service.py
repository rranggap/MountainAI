import json
import logging
from pathlib import Path
from typing import Any
from backend.models.video_result import VideoResult

logger = logging.getLogger(__name__)

class CacheService:
    def __init__(self, cache_dir: str = "backend/cache/data"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get(self, video_hash: str) -> VideoResult | None:
        cache_file = self.cache_dir / f"{video_hash}.json"
        if not cache_file.exists():
            return None
        try:
            data = json.loads(cache_file.read_text())
            return VideoResult.model_validate(data)
        except Exception:
            logger.exception("Failed to load cache for %s", video_hash)
            return None

    def save(self, video_hash: str, result: VideoResult) -> None:
        cache_file = self.cache_dir / f"{video_hash}.json"
        cache_file.write_text(result.model_dump_json())
        logger.info("Cache saved for %s", video_hash)