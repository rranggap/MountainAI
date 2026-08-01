import hashlib
from pathlib import Path

class HashService:
    @staticmethod
    def get_video_hash(video_path: Path, chunk_size: int = 8192) -> str:
        """Generate SHA256 hash for a video file."""
        sha256 = hashlib.sha256()
        with open(video_path, "rb") as f:
            while chunk := f.read(chunk_size):
                sha256.update(chunk)
        return sha256.hexdigest()