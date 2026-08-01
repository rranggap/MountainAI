import asyncio
import logging
from backend.workers.state import WorkerState

logger = logging.getLogger(__name__)

class WorkerExecution:
    def __init__(self, worker_id, executor, retry_handler, queue):
        self.worker_id = worker_id
        self.executor = executor
        self.retry_handler = retry_handler
        self.queue = queue

    async def execute(self, task, lifecycle):
        lifecycle.state = WorkerState.RUNNING
        start_time = asyncio.get_event_loop().time()
        try:
            await self.executor.execute(task)
            await self.queue.ack(task)
            
            duration = asyncio.get_event_loop().time() - start_time
            from backend.workers.metrics_registry import MetricsRegistry
            await MetricsRegistry.record_execution_time(task.metadata.type, duration)
        except Exception as e:
            logger.exception("Worker %d failed task %s", self.worker_id, task.id)
            await self.retry_handler.handle_failure(task, e, self.queue)
        finally:
            lifecycle.state = WorkerState.IDLE
