import sqlite3
from typing import List, Optional
from backend.workers.task import Task

class TaskRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def execute_transaction(self, operations: List[tuple]):
        """Execute multiple operations in a single transaction."""
        with self._get_conn() as conn:
            try:
                for query, params in operations:
                    conn.execute(query, params)
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    def find_runnable_tasks(self) -> List[Task]:
        with self._get_conn() as conn:
            # Logic: status PENDING and all dependencies COMPLETED
            cursor = conn.execute("SELECT * FROM tasks WHERE status = 'PENDING' AND deps_resolved = 1")
            return [Task(**dict(row)) for row in cursor.fetchall()]

    def find_pipeline_tasks(self, pipeline_id: str) -> List[Task]:
        with self._get_conn() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE pipeline_id = ?", (pipeline_id,))
            return [Task(**dict(row)) for row in cursor.fetchall()]

    def find_failed_tasks(self) -> List[Task]:
        with self._get_conn() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE status = 'FAILED'")
            return [Task(**dict(row)) for row in cursor.fetchall()]

    def find_retryable_tasks(self) -> List[Task]:
        with self._get_conn() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE status = 'FAILED' AND retry_count < max_retries")
            return [Task(**dict(row)) for row in cursor.fetchall()]

    def find_gpu_tasks(self) -> List[Task]:
        with self._get_conn() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE requires_gpu = 1 AND status = 'PENDING'")
            return [Task(**dict(row)) for row in cursor.fetchall()]

    def find_expired_leases(self) -> List[Task]:
        with self._get_conn() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE lease_expires < datetime('now') AND status = 'RUNNING'")
            return [Task(**dict(row)) for row in cursor.fetchall()]

    def get_stats(self) -> dict:
        with self._get_conn() as conn:
            stats = {}
            cursor = conn.execute("SELECT status, count(*) as count FROM tasks GROUP BY status")
            for row in cursor:
                stats[row["status"]] = row["count"]
            
            stats["by_type"] = {}
            cursor = conn.execute("SELECT task_type, count(*) as count FROM tasks GROUP BY task_type")
            for row in cursor:
                stats["by_type"][row["task_type"]] = row["count"]
            return stats

    def update_status(self, task_id: str, status: str):
        with self._get_conn() as conn:
            conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
            conn.commit()

    def are_dependencies_met(self, dep_ids: List[str]) -> bool:
        if not dep_ids:
            return True
        with self._get_conn() as conn:
            placeholders = ",".join(["?"] * len(dep_ids))
            cursor = conn.execute(
                f"SELECT count(*) FROM tasks WHERE id IN ({placeholders}) AND status != 'COMPLETED'",
                dep_ids
            )
            row = cursor.fetchone()
            return row[0] == 0
