import time
import logging

logger = logging.getLogger(__name__)

class WorkerLease:
    def __init__(self, worker_id, queue):
        self.worker_id = worker_id
        self.queue = queue
        self.lease_id = None
        self.expires_at = 0

    async def acquire(self, task_id: str, duration: int = 30):
        self.lease_id = await self.queue.acquire_lease(task_id, self.worker_id, duration)
        self.expires_at = time.time() + duration
        return self.lease_id is not None

    async def renew(self, task_id: str, duration: int = 30):
        success = await self.queue.renew_lease(task_id, self.lease_id, duration)
        if success:
            self.expires_at = time.time() + duration
        return success

    async def release(self, task_id: str):
        await self.queue.release_lease(task_id, self.lease_id)
        self.lease_id = None

    async def is_expired(self):
        return time.time() > self.expires_at

    async def steal(self, task_id: str):
        return await self.queue.steal_lease(task_id)