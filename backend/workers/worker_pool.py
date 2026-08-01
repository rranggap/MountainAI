import asyncio
from typing import Dict, Optional, List
from backend.workers.worker_coordinator import WorkerCoordinator
from backend.workers.worker_snapshot import WorkerSnapshot

class WorkerPool:
    def __init__(self, policy):
        self._workers: Dict[int, WorkerCoordinator] = {}
        self._lock = asyncio.Lock()
        self.policy = policy

    async def register(self, worker: WorkerCoordinator):
        async with self._lock:
            self._workers[worker.worker_id] = worker

    async def unregister(self, worker_id: int):
        async with self._lock:
            if worker_id in self._workers:
                del self._workers[worker_id]

    async def find_best(self, requirements: dict) -> Optional[WorkerCoordinator]:
        async with self._lock:
            candidates = tuple(w for w in self._workers.values() if w.services.capability.matches(requirements))
        
        if not candidates:
            return None
        return self.policy.select(list(candidates))

    async def get_stats(self) -> List[WorkerSnapshot]:
        async with self._lock:
            workers = tuple(self._workers.values())
        return [w.get_snapshot() for w in workers]

    async def get_worker(self, worker_id: int) -> Optional[WorkerCoordinator]:
        async with self._lock:
            return self._workers.get(worker_id)
