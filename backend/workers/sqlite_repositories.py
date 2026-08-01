import sqlite3
from typing import Dict, List, Optional
from backend.workers.pipeline_models import PipelineState, PipelineStatus

class SQLiteQueueRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

class SQLiteLeaseRepository(SQLiteQueueRepository):
    def acquire_lease(self, task_id: str, worker_id: int, duration: int):
        with self._get_conn() as conn:
            conn.execute("UPDATE tasks SET worker_id = ?, lease_expires = datetime('now', ?) WHERE id = ?", 
                         (worker_id, f"+{duration} seconds", task_id))

class SQLiteStatsRepository(SQLiteQueueRepository):
    def get_queue_stats(self) -> Dict:
        with self._get_conn() as conn:
            cursor = conn.execute("SELECT task_type, count(*) FROM tasks WHERE status = 'PENDING' GROUP BY task_type")
            return dict(cursor.fetchall())

class SQLitePipelineRepository(SQLiteQueueRepository):
    def save_pipeline(self, pipeline: PipelineState):
        with self._get_conn() as conn:
            conn.execute("INSERT OR REPLACE INTO pipelines (id, version, status, metadata) VALUES (?, ?, ?, ?)",
                         (pipeline.pipeline_id, pipeline.version, pipeline.status.value, str(pipeline.metadata)))