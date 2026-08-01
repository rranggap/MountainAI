import asyncio
import logging
from backend.workers.state import WorkerState

logger = logging.getLogger(__name__)

class WorkerLifecycle:
    def __init__(self, worker_id, queue, executor, event_bus=None):
        self.worker_id = worker_id
        self.queue = queue
        self.executor = executor
        self.event_bus = event_bus
        self.state = WorkerState.STOPPED
        self._running = False

    async def run(self, run_loop_callback):
        self._running = True
        while self._running:
            try:
                await run_loop_callback()
            except Exception:
                logger.exception("Worker %d crashed, restarting...", self.worker_id)
                await asyncio.sleep(1)
        self.state = WorkerState.STOPPED