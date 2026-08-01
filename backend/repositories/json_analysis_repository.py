import json
from pathlib import Path
from backend.models.video_result import VideoResult

class JSONAnalysisRepository:
    def __init__(self, storage_dir: str = "backend/data/analysis"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save(self, result: VideoResult) -> str:
        analysis_id = str(hash(result.metadata.video_name)) # Simplified ID
        file_path = self.storage_dir / f"{analysis_id}.json"
        file_path.write_text(result.model_dump_json())
        return analysis_id

    def get(self, analysis_id: str) -> VideoResult | None:
        file_path = self.storage_dir / f"{analysis_id}.json"
        if not file_path.exists():
            return None
        return VideoResult.model_validate_json(file_path.read_text())

    def list(self) -> list[VideoResult]:
        return [VideoResult.model_validate_json(f.read_text()) for f in self.storage_dir.glob("*.json")]

    def delete(self, analysis_id: str) -> None:
        file_path = self.storage_dir / f"{analysis_id}.json"
        if file_path.exists():
            file_path.unlink()