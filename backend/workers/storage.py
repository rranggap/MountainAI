import aiosqlite
from typing import Optional, List, Dict, Any

class SQLiteStorage:
    def __init__(self, db_path: str = "mountain_ai.db"):
        self.db_path = db_path

    def get_connection(self):
        return aiosqlite.connect(self.db_path)

    async def save_task(self, task: Any):
        async with self.get_connection() as db:
            await db.execute("INSERT INTO task_queue (id, status, payload) VALUES (?, ?, ?)", 
                             (task.id, task.status, str(task.payload)))
            await db.commit()

    async def update_status(self, task_id: str, status: str, claimed_until: Optional[str] = None):
        async with self.get_connection() as db:
            await db.execute("UPDATE task_queue SET status = ?, claimed_until = ? WHERE id = ?", 
                             (status, claimed_until, task_id))
            await db.commit()

    async def claim_next(self) -> Optional[Dict]:
        async with self.get_connection() as db:
            async with db.execute("SELECT * FROM task_queue WHERE status = 'PENDING' LIMIT 1") as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def delete(self, task_id: str):
        async with self.get_connection() as db:
            await db.execute("DELETE FROM task_queue WHERE id = ?", (task_id,))
            await db.commit()

    async def recover_orphans(self, threshold: str):
        async with self.get_connection() as db:
            await db.execute("UPDATE task_queue SET status = 'PENDING', claimed_until = NULL WHERE status = 'RUNNING' AND claimed_until < ?", (threshold,))
            await db.commit()

    async def list_tasks(self, status: str) -> List[Dict]:
        async with self.get_connection() as db:
            async with db.execute("SELECT * FROM task_queue WHERE status = ?", (status,)) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]