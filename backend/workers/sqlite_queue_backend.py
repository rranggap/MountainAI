import json
import aiosqlite
from typing import Optional
from backend.workers.queue_backend import QueueBackend
from backend.workers.task import Task

class SQLiteQueueBackend(QueueBackend):
    def __init__(self, db_path: str = "mountain_ai.db"):
        self.db_path = db_path
        self._db = None

    async def _get_db(self):
        if self._db is None:
            self._db = await aiosqlite.connect(self.db_path)
            self._db.row_factory = aiosqlite.Row
        return self._db

    async def enqueue(self, task: Task):
        from backend.workers.task_serializer import TaskSerializer
        db = await self._get_db()
        
        data = {
            "metadata": TaskSerializer.serialize(task.metadata),
            "context": TaskSerializer.serialize(task.context),
            "execution": TaskSerializer.serialize(task.execution),
            "result": TaskSerializer.serialize(task.result),
            "payload": task.payload
        }
        
        await db.execute(
            "INSERT OR REPLACE INTO task_queue (id, status, task_type, priority, pipeline_id, data) VALUES (?, ?, ?, ?, ?, ?)",
            (
                task.metadata.id, 
                task.result.status, 
                task.metadata.type, 
                task.metadata.priority, 
                task.metadata.pipeline_id, 
                json.dumps(data)
            )
        )
        await db.commit()

    async def dequeue(self) -> Optional[Task]:
        from backend.workers.task_serializer import TaskSerializer
        from backend.workers.task_models import TaskMetadata, TaskContext, TaskExecution, TaskResult
        db = await self._get_db()
        
        async with db.execute(
            """
            UPDATE task_queue 
            SET status = 'RUNNING', claimed_until = datetime('now', '+30 seconds') 
            WHERE id = (
                SELECT id FROM task_queue 
                WHERE status = 'PENDING' OR (status = 'RUNNING' AND claimed_until < datetime('now')) 
                ORDER BY priority DESC, created_at ASC LIMIT 1
            )
            RETURNING *
            """
        ) as cursor:
            row = await cursor.fetchone()
            await db.commit()
            
            if not row:
                return None
            
            data = json.loads(row["data"])
            metadata = TaskSerializer.from_dict(data["metadata"], TaskMetadata)
            context = TaskSerializer.from_dict(data["context"], TaskContext)
            execution = TaskSerializer.from_dict(data["execution"], TaskExecution)
            result = TaskSerializer.from_dict(data["result"], TaskResult)
            
            return Task(metadata, context, execution, result, data["payload"])

    async def ack(self, task: Task):
        db = await self._get_db()
        await db.execute("DELETE FROM task_queue WHERE id = ?", (task.metadata.id,))
        await db.commit()

    async def fail(self, task: Task):
        db = await self._get_db()
        await db.execute("UPDATE task_queue SET status = 'FAILED' WHERE id = ?", (task.metadata.id,))
        await db.commit()

    async def retry(self, task: Task):
        db = await self._get_db()
        await db.execute("UPDATE task_queue SET status = 'PENDING' WHERE id = ?", (task.metadata.id,))
        await db.commit()

    async def cancel(self, task_id: str):
        db = await self._get_db()
        await db.execute("DELETE FROM task_queue WHERE id = ?", (task_id,))
        await db.commit()

    async def heartbeat(self, task_id: str):
        db = await self._get_db()
        await db.execute("UPDATE task_queue SET claimed_until = datetime('now', '+30 seconds') WHERE id = ?", (task_id,))
        await db.commit()

    async def shutdown(self):
        if self._db:
            await self._db.close()