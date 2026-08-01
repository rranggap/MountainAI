import asyncio
import logging
from typing import Optional
from backend.workers.task import Task
from backend.workers.queue import TaskQueue
from backend.workers.executor import TaskExecutor
from backend.workers.worker_lifecycle import WorkerLifecycle
from backend.workers.worker_lease import WorkerLease
from backend.workers.worker_retry import WorkerRetry
from backend.workers.worker_execution import WorkerExecution
from backend.workers.health_collectors import CPUCollector, MemoryCollector
from backend.workers.gpu_collector import GPUCollector
from backend.workers.health_models import WorkerHealth, CPUHealth, MemoryHealth, GPUHealth
from backend.workers.worker_snapshot import WorkerSnapshot

logger = logging.getLogger(__name__)

class Worker:
    def __init__(self, worker_id: int, queue: TaskQueue, executor: TaskExecutor, capability=None, dlq=None, retry_policy=None, event_bus=None, pause_event=None):
        self.worker_id = worker_id
        self.event_bus = event_bus
        self.capability = capability
        self.pause_event = pause_event or asyncio.Event()
        self.pause_event.set()
        self._lock = asyncio.Lock()
        self.current_load = 0.0
        self.loaded_models = set()
        self._monitor = None  # Set via send_heartbeat; single source of truth for health
        self.version = 0
        
        # Components
        self.lifecycle = WorkerLifecycle(worker_id, queue, executor, event_bus)
        self.lease = WorkerLease(worker_id, queue)
        self.retry_handler = WorkerRetry(retry_policy)
        self.execution = WorkerExecution(worker_id, executor, self.retry_handler, queue)
        self.collectors = [CPUCollector(), MemoryCollector(), GPUCollector()]

    async def run(self):
        await self.lifecycle.run(self._run_loop)

    async def dispatch(self, task: Task):
        async with self._lock:
            self.version += 1
            await self.execution.execute(task, self.lifecycle)
            self.version += 1

    async def send_heartbeat(self, monitor):
        self.version += 1
        self._monitor = monitor
        
        raw_data = {}
        for collector in self.collectors:
            raw_data.update(collector.collect())
        
        health = WorkerHealth(
            cpu=CPUHealth(usage=raw_data.get("cpu_usage", 0.0)),
            memory=MemoryHealth(usage=raw_data.get("memory_usage", 0.0)),
            gpu=GPUHealth(
                usage=raw_data.get("gpu_usage", 0.0),
                temp_c=raw_data.get("gpu_temp_c", 0.0),
                vram_used=raw_data.get("vram_used", 0.0),
                vram_total=raw_data.get("vram_total", 0.0)
            )
        )
        # Monitor is the single source of truth for health data
        monitor.update_health(self.worker_id, health)

    async def _run_loop(self):
        from backend.events.worker_events import WorkerStarted, WorkerStopped
        if self.event_bus:
            await self.event_bus.publish(WorkerStarted(worker_id=self.worker_id))
            
        while self.lifecycle._running:
            await asyncio.sleep(60)
        
        if self.event_bus:
            await self.event_bus.publish(WorkerStopped(worker_id=self.worker_id))

    def get_snapshot(self) -> WorkerSnapshot:
        # Read health from monitor (single source of truth), not from local state
        health = self._monitor.get_health(self.worker_id) if self._monitor else WorkerHealth()
        return WorkerSnapshot(
            worker_id=self.worker_id,
            health=health,
            loaded_models=frozenset(self.loaded_models),
            version=self.version,
            capability=self.capability
        )

    def stop(self):
        self.lifecycle._running = False
        self.pause_event.set()
