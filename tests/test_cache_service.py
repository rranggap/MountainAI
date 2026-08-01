import pytest
import tempfile
from unittest.mock import MagicMock
from pathlib import Path
from backend.services.cache.cache_service import CacheService
from backend.models.video_result import VideoResult

def test_cache_save_and_get():
    with tempfile.TemporaryDirectory() as tmpdir:
        cache = CacheService(cache_dir=tmpdir)
        video_hash = "test_hash"
        
        # Mock result
        result = MagicMock(spec=VideoResult)
        result.model_dump_json.return_value = '{"test": "data"}'
        
        cache.save(video_hash, result)
        
        # Verify file exists
        assert (Path(tmpdir) / f"{video_hash}.json").exists()
        
        # Test get (mocking model_validate)
        result = cache.get(video_hash)
        assert result is None
