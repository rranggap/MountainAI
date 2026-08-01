from typing import Optional, TYPE_CHECKING
from backend.workers.queue_backend import QueueBackend
from backend.workers.task import Task

if TYPE_CHECKING:
    from backend.workers.queue_metrics import QueueMetrics

class TaskQueue:
    def __init__(self, backend: QueueBackend):
        self.backend = backend

    async def enqueue(self, task: Task):
        # Orchestration: Check dependencies or schedule delayed execution here
        await self.backend.enqueue(task)

    async def dequeue(self) -> Optional[Task]:
        # Orchestration: Priority aging, dependency resolution, batching
        task = await self.backend.dequeue()
        if task and self._is_ready(task):
            return task
        return None

    def _is_ready(self, task: Task) -> bool:
        # Logic for dependency resolution
        return True

    async def ack(self, task: Task):
        await self.backend.ack(task)

    async def fail(self, task: Task):
        await self.backend.fail(task)

    async def retry(self, task: Task):
        await self.backend.retry(task)

    async def cancel(self, task_id: str):
        await self.backend.cancel(task_id)

    async def heartbeat(self, task_id: str):
        await self.backend.heartbeat(task_id)

    async def get_pending_tasks(self) -> list:
        return await self.backend.get_tasks_by_status("PENDING")

    async def get_waiting_dependency_tasks(self) -> list:
        return await self.backend.get_tasks_by_status("WAITING_DEPENDENCY")

    async def update_task_status(self, task_id: str, status: str):
        await self.backend.update_status(task_id, status)

    async def are_dependencies_met(self, dep_ids: list) -> bool:
        return await self.backend.are_dependencies_met(dep_ids)

    async def stats(self) -> "QueueMetrics":
        from backend.workers.queue_metrics import QueueMetrics
        counts = await self.backend.get_stats()
            
        return QueueMetrics(
            waiting=counts.get("PENDING", 0),
            completed=counts.get("COMPLETED", 0),
            failed=counts.get("FAILED", 0),
            throughput=0.0,
            by_type=counts.get("by_type", {})
        )

    async def shutdown(self):
        await self.backend.shutdown()
