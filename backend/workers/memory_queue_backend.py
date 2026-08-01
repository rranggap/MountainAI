import asyncio
from typing import Optional, Dict
from backend.workers.queue_backend import QueueBackend
from backend.workers.task import Task

class MemoryQueueBackend(QueueBackend):
    def __init__(self):
        self.queue = asyncio.Queue()
        self.tasks: Dict[str, Task] = {}

    async def enqueue(self, task: Task):
        self.tasks[task.id] = task
        await self.queue.put(task)

    async def dequeue(self) -> Optional[Task]:
        if self.queue.empty():
            return None
        return await self.queue.get()

    async def ack(self, task: Task):
        if task.id in self.tasks:
            del self.tasks[task.id]

    async def fail(self, task: Task):
        from backend.workers.task_status import TaskStatus
        task.result.status = TaskStatus.FAILED.value
        self.tasks[task.id] = task

    async def retry(self, task: Task):
        from backend.workers.task_status import TaskStatus
        task.result.status = TaskStatus.PENDING.value
        await self.enqueue(task)

    async def cancel(self, task_id: str):
        if task_id in self.tasks:
            del self.tasks[task_id]

    async def heartbeat(self, task_id: str):
        # In-memory doesn't strictly need lease tracking, but update timestamp if needed
        pass

    def stats(self):
        from backend.workers.queue_metrics import QueueMetrics
        return QueueMetrics(waiting=self.queue.qsize(), throughput=0.0, completed=0, failed=0)

    async def shutdown(self):
        pass
