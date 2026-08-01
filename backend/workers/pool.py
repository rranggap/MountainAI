import asyncio
import os
import logging
from typing import List, Optional, Dict, TYPE_CHECKING
from backend.workers.worker import Worker
from backend.workers.queue import TaskQueue

if TYPE_CHECKING:
    from backend.workers.capability_models import WorkerCapability
from backend.workers.executor import TaskExecutor, DefaultTaskExecutor
from backend.workers.dlq import DeadLetterQueue

logger = logging.getLogger(__name__)

class WorkerPool:
    def __init__(self, size: Optional[int] = None, queue: TaskQueue = None, executor: TaskExecutor = None, dlq: DeadLetterQueue = None):
        self.size = size or os.cpu_count() or 4
        self.queue = queue
        self.executor = executor or DefaultTaskExecutor()
        self.dlq = dlq or DeadLetterQueue()
        self.workers: List[Worker] = []
        self._tasks: Dict[int, asyncio.Task] = {}
        self._pause_event = asyncio.Event()
        self._pause_event.set()
        self._next_id = 0

    @property
    def idle_workers(self) -> List[Worker]:
        from backend.workers.state import WorkerState
        return [w for w in self.workers if w.state == WorkerState.IDLE]

    @property
    def running_workers(self) -> List[Worker]:
        from backend.workers.state import WorkerState
        return [w for w in self.workers if w.state == WorkerState.RUNNING]

    async def start(self):
        for _ in range(self.size):
            await self.spawn_worker()
        asyncio.create_task(self._monitor_workers())

    async def spawn_worker(self, worker_type: str = "default"):
        from backend.workers.worker_factory import WorkerFactory
        worker_id = self._next_id
        self._next_id += 1
        worker = WorkerFactory.create(worker_id, self.queue, self.executor, self.dlq, worker_type)
        self.workers.append(worker)
        self._tasks[worker_id] = asyncio.create_task(self._run_and_monitor(worker))

    async def _run_and_monitor(self, worker):
        try:
            # Worker now waits for dispatch, not running loop internally
            await worker.run()
        finally:
            logger.warning("Worker %d crashed, removing", worker.worker_id)
            self.workers = [w for w in self.workers if w.worker_id != worker.worker_id]
            self._tasks.pop(worker.worker_id, None)

    async def _monitor_workers(self):
        while True:
            await asyncio.sleep(10)
            while len(self.workers) < self.size:
                logger.info("Replacing crashed worker")
                await self.spawn_worker()

    async def shutdown_worker(self):
        if not self.workers:
            return
        worker = self.workers.pop()
        worker.stop()
        task = self._tasks.pop(worker.worker_id, None)
        if task:
            task.cancel()

    def pause(self):
        self._pause_event.clear()

    def resume(self):
        self._pause_event.set()

    async def stop(self, timeout: float = 30.0):
        for worker in self.workers:
            worker.stop()
        
        if self._tasks:
            await asyncio.wait(self._tasks.values(), timeout=timeout)
        self._tasks.clear()
        self.workers.clear()
