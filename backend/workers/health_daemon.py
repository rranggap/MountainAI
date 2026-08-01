import asyncio
import logging
import time
from typing import Dict, Optional
from backend.workers.health_models import WorkerHealth

logger = logging.getLogger(__name__)

class HealthDaemon:
    def __init__(self, metrics_registry, event_bus, heartbeat_timeout: float = 15.0):
        self._metrics: Dict[int, tuple[WorkerHealth, float]] = {}
        self._running = True
        self._metrics_registry = metrics_registry
        self._event_bus = event_bus
        self._heartbeat_timeout = heartbeat_timeout

    async def run(self):
        while self._running:
            await asyncio.sleep(5)
            # Cleanup expired workers
            now = time.time()
            expired = [wid for wid, (_, ts) in self._metrics.items() if now - ts > self._heartbeat_timeout]
            for wid in expired:
                del self._metrics[wid]
                logger.info(f"Worker {wid} expired due to heartbeat timeout")
                await self._event_bus.publish("WorkerExpired", {"worker_id": wid})

    def update_worker_health(self, worker_id: int, health: WorkerHealth):
        self._metrics[worker_id] = (health, time.time())
        # Export to registry
        asyncio.create_task(self._safe_record_telemetry(str(worker_id), health))

    async def _safe_record_telemetry(self, worker_id: str, health: WorkerHealth):
        try:
            await self._metrics_registry.record_worker_telemetry(
                worker_id, health.cpu, health.gpu, health.memory
            )
        except Exception:
            logger.exception(f"Failed to record telemetry for worker {worker_id}")

    def get_health(self, worker_id: int) -> Optional[WorkerHealth]:
        data = self._metrics.get(worker_id)
        if not data:
            return None
        health, ts = data
        if time.time() - ts > self._heartbeat_timeout:
            return None
        return health

    def stop(self):
        self._running = False
