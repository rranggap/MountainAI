import json
from backend.workers.repositories.base import BaseRepository
from backend.workers.task import Task

class QueueRepository(BaseRepository):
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
            (task.metadata.id, task.result.status.value, task.metadata.type, task.metadata.priority, task.metadata.pipeline_id, json.dumps(data))
        )
        await db.commit()
        await db.close()

    async def dequeue(self):
        from backend.workers.task_serializer import TaskSerializer
        from backend.workers.task_models import TaskMetadata, TaskContext, TaskExecution, TaskResult
        db = await self._get_db()
        async with db.execute(
            "UPDATE task_queue SET status = 'RUNNING', claimed_until = datetime('now', '+30 seconds') WHERE id = (SELECT id FROM task_queue WHERE status = 'PENDING' OR (status = 'RUNNING' AND claimed_until < datetime('now')) ORDER BY priority DESC, created_at ASC LIMIT 1) RETURNING *"
        ) as cursor:
            row = await cursor.fetchone()
            await db.commit()
            if not row:
                await db.close()
                return None
            data = json.loads(row["data"])
            task = Task(
                TaskSerializer.from_dict(data["metadata"], TaskMetadata),
                TaskSerializer.from_dict(data["context"], TaskContext),
                TaskSerializer.from_dict(data["execution"], TaskExecution),
                TaskSerializer.from_dict(data["result"], TaskResult),
                data["payload"]
            )
            await db.close()
            return task