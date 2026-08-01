import asyncio
from backend.workers.task import Task
from backend.workers.queue import TaskQueue, QueueBackend
from backend.workers.pool import WorkerPool
from backend.workers.validator import ValidatorFactory
from backend.workers.manager_status import ManagerStatus
from backend.workers.state import WorkerState
from backend.workers.metrics_registry import MetricsRegistry

class WorkerManager:
    def __init__(self, backend: QueueBackend, min_workers: int = 2, max_workers: int = 16):
        self.queue = TaskQueue(backend)
        self.min_workers = min_workers
        self.max_workers = max_workers
        self.pool = WorkerPool(min_workers, self.queue)
        self._monitor_task = None

    async def start(self):
        await self.pool.start()
        self._monitor_task = asyncio.create_task(self._monitor_scaling())

    async def stop(self):
        if self._monitor_task:
            self._monitor_task.cancel()
        await self.pool.stop()

    async def _monitor_scaling(self):
        registry = MetricsRegistry()
        while True:
            await asyncio.sleep(10)
            stats = self.queue.stats()
            by_type = getattr(stats, "by_type", {})
            
            workers = self.pool.workers
            current_count = len(workers)
            
            # Aggregate health metrics
            avg_cpu = 0.0
            avg_gpu = 0.0
            avg_vram = 0.0
            if workers:
                healths = [self.pool.monitor.health_data.get(w.worker_id) for w in workers]
                valid_healths = [h for h in healths if h]
                if valid_healths:
                    avg_cpu = sum(h.cpu_percent for h in valid_healths) / len(valid_healths)
                    avg_gpu = sum(h.gpu_percent for h in valid_healths) / len(valid_healths)
                    avg_vram = sum(h.vram_percent for h in valid_healths) / len(valid_healths)
            
            # Scaling logic: Compute time + Resource pressure
            total_estimated_time = 0.0
            for t_type, count in by_type.items():
                avg_time = registry.get_average(t_type)
                total_estimated_time += (avg_time * count)
            
            # Trigger spawn if work exists OR resources are saturated (e.g., GPU > 80%)
            gpu_saturated = avg_gpu > 80.0 or avg_vram > 85.0
            work_pending = total_estimated_time > 300
            
            if (work_pending or gpu_saturated) and current_count < self.max_workers:
                await self.pool.spawn_worker()
            elif total_estimated_time < 60 and avg_cpu < 50.0 and current_count > self.min_workers:
                await self.pool.shutdown_worker()

    async def submit(self, task: Task) -> str:
        validator = ValidatorFactory.get_validator(task)
        if validator:
            validator.validate(task)
        await self.queue.enqueue(task)
        return task.id

    def status(self) -> ManagerStatus:
        stats = self.queue.stats()
        workers = self.pool.workers
        
        return ManagerStatus(
            worker_count=len(workers),
            idle_workers=len([w for w in workers if w.lifecycle.state == WorkerState.IDLE]),
            running_workers=len([w for w in workers if w.lifecycle.state == WorkerState.RUNNING]),
            worker_health={str(w.worker_id): "HEALTHY" for w in workers},
            uptime_seconds=0.0,
            waiting=stats.waiting,
            running=len([w for w in workers if w.lifecycle.state == WorkerState.RUNNING]),
            completed=stats.completed,
            failed=stats.failed,
            retry=0,
            dlq=0,
            queue_depth=stats.waiting,
            completed_last_hour=0,
            throughput=stats.throughput,
            avg_duration=0.0,
            success_rate=stats.completed / (stats.completed + stats.failed) if (stats.completed + stats.failed) > 0 else 1.0,
            queue_latency=0.0,
            avg_retry=0.0
        )
