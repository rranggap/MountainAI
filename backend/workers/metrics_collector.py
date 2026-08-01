import asyncio
from typing import Dict, Any

class MetricsCollector:
    def __init__(self, pool, lease_manager, queue, dlq, repository):
        self.pool = pool
        self.lease_manager = lease_manager
        self.queue = queue
        self.dlq = dlq
        self.repository = repository
        self.metrics: Dict[str, Any] = {}

    async def collect(self):
        self.metrics = {
            "worker_count": len(self.pool.workers),
            "active_leases": await self.lease_manager.count_active(),
            "queue_size": await self.queue.size(),
            "dlq_size": await self.dlq.size(),
            "pending_tasks": len(await self.repository.list_by_status("PENDING")),
            "running_tasks": len(await self.repository.list_by_status("RUNNING")),
        }
        return self.metrics