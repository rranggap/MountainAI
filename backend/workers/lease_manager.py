import asyncio
from datetime import datetime, timedelta
from backend.workers.repositories import LeaseRepository

class LeaseManager:
    def __init__(self, lease_repo: LeaseRepository, storage):
        self.lease_repo = lease_repo
        self.storage = storage
        self._running = False

    async def start(self):
        self._running = True
        while self._running:
            await self._recover_expired()
            await asyncio.sleep(10)

    async def renew(self, task_id: str):
        await self.lease_repo.renew_lease(task_id)

    async def _recover_expired(self):
        now = datetime.utcnow().isoformat()
        async with self.storage.get_connection() as db:
            await db.execute("UPDATE task_queue SET status = 'PENDING' WHERE status = 'RUNNING' AND claimed_until < ?", (now,))
            await db.commit()

    def stop(self):
        self._running = False