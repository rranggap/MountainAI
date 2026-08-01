import asyncio
from backend.workers.repositories import TaskRepository
from backend.workers.lease_sweeper import LeaseSweeper

class LeaseScheduler:
    def __init__(self, repository: TaskRepository, sweeper: LeaseSweeper, interval=30):
        self.repository = repository
        self.sweeper = sweeper
        self.interval = interval
        self._running = False

    async def start(self):
        self._running = True
        # Jalankan sweeper sebagai task background
        asyncio.create_task(self.sweeper.start())
        
        while self._running:
            # Logika renew lease untuk task yang sedang berjalan bisa ditambahkan di sini
            await asyncio.sleep(self.interval)

    def stop(self):
        self._running = False
        self.sweeper.stop()