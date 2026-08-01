import asyncio
import logging
from typing import List
from backend.workers.task import Task
from backend.workers.worker_snapshot import WorkerSnapshot
from backend.workers.health_models import WorkerHealth
from backend.workers.worker_services import WorkerServices

logger = logging.getLogger(__name__)

class WorkerCoordinator:
    def __init__(self, worker_id: int, services: WorkerServices):
        self.worker_id = worker_id
        self.services = services
        self.current_load = 0.0
        self._loaded_models: frozenset[str] = frozenset()
        self._lock = asyncio.Lock()
        self.version = 0

    async def dispatch(self, task: Task):
        async with self.services.metrics.timer("dispatch_latency", {"worker_id": str(self.worker_id)}):
            async with self._lock:
                self.version += 1
                await self.services.execution.execute(task, self.services.progress)
                self.version += 1

    async def send_heartbeat(self):
        async with self.services.metrics.timer("heartbeat_duration", {"worker_id": str(self.worker_id)}):
            self.version += 1
            health = self.services.heartbeat.get_current_health()
            self.services.health_daemon.update_worker_health(self.worker_id, health)

    def get_snapshot(self) -> WorkerSnapshot:
        # Membaca dari HealthDaemon untuk efisiensi (registry-based)
        health = self.services.health_daemon.get_worker_health(self.worker_id)
        return WorkerSnapshot(
            worker_id=self.worker_id,
            health=health,
            capability=self.services.capability,
            current_load=self.current_load,
            loaded_models=self._loaded_models,
            is_idle=self.services.lifecycle.is_idle(),
            version=self.version
        )

    async def update_models(self, models: frozenset[str]):
        async with self._lock:
            self.version += 1
            self._loaded_models = models

    async def run(self):
        await self.services.lifecycle.run()

    def stop(self):
        self.services.lifecycle.stop()
