import json
from backend.database.sqlite import SQLiteDatabase
from backend.models.video_result import VideoResult
from backend.repositories.analysis_repository import AnalysisRepository

class SQLiteAnalysisRepository(AnalysisRepository):
    def __init__(self, db: SQLiteDatabase):
        self.db = db

    def save(self, result: VideoResult) -> str:
        analysis_id = str(hash(result.metadata.video_name))
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO analysis (id, filename, hook_score, engagement_score, total_score, data_json) VALUES (?, ?, ?, ?, ?, ?)",
                (analysis_id, result.metadata.video_name, result.hook_score, result.engagement_score, result.total_score, result.model_dump_json())
            )
        return analysis_id

    def get(self, analysis_id: str) -> VideoResult | None:
        with self.db.get_connection() as conn:
            row = conn.execute("SELECT data_json FROM analysis WHERE id = ?", (analysis_id,)).fetchone()
            return VideoResult.model_validate_json(row[0]) if row else None

    def list(self) -> list[VideoResult]:
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT data_json FROM analysis").fetchall()
            return [VideoResult.model_validate_json(row[0]) for row in rows]

    def delete(self, analysis_id: str) -> None:
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM analysis WHERE id = ?", (analysis_id,))