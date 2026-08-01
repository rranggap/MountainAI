import asyncio
import logging
from typing import Any, Dict, List, Optional
from backend.workers.queue import TaskQueue
from backend.workers.worker import Worker

logger = logging.getLogger(__name__)

class TaskScheduler:
    def __init__(self, queue: TaskQueue, dispatcher: Any, event_bus=None):
        self.queue = queue
        self.dispatcher = dispatcher
        self.event_bus = event_bus
        self._running = False
        self._notify_event = asyncio.Event()
        self._dispatch_semaphore = asyncio.Semaphore(8)

    async def start(self):
        self._running = True
        if self.event_bus:
            await self.event_bus.subscribe("task_enqueued", self._on_task_enqueued)
        asyncio.create_task(self._run_loop())

    async def _on_task_enqueued(self, event):
        self._notify_event.set()

    async def _run_loop(self):
        while self._running:
            await self._resolve_dependencies()
            await self._dispatch_tasks()
            try:
                await asyncio.wait_for(self._notify_event.wait(), timeout=30.0)
                self._notify_event.clear()
            except asyncio.TimeoutError:
                continue

    async def _dispatch_tasks(self):
        task_ids = await self.queue.get_pending_tasks()
        
        async def _dispatch_single(task_id):
            async with self._dispatch_semaphore:
                task = await self.queue.backend.get_task(task_id)
                requirements = task.execution.requirements
                
                # Scoring-based dispatch
                best_worker = await self._select_best_worker(task, requirements)
                if best_worker:
                    await best_worker.dispatch(task)

        await asyncio.gather(*[_dispatch_single(tid) for tid in task_ids])

    async def _select_best_worker(self, task: Any, requirements: Dict) -> Optional[Worker]:
        candidates = self.dispatcher.get_candidates(requirements)
        idle_workers = [w for w in candidates if w._is_idle]
        
        if not idle_workers:
            return None
            
        return self._score_and_select(task, idle_workers)

    def _score_and_select(self, task: Any, workers: List[Worker]) -> Optional[Worker]:
        scored_workers = []
        for worker in workers:
            score = self._calculate_score(task, worker)
            scored_workers.append((score, worker))
            
        if not scored_workers:
            return None
            
        return max(scored_workers, key=lambda x: x[0])[1]

    def _calculate_score(self, task: Any, worker: Worker) -> float:
        score = 100.0
        
        # Model Affinity (Warm Cache)
        if task.execution.requirements.model_name in worker.loaded_models:
            score += 50.0
            
        # Resource Fragmentation (VRAM/RAM)
        vram_usage = worker.health.vram_used / worker.health.vram_total
        score -= (vram_usage * 30.0)
        
        # Historical Runtime (Load Balancing)
        score -= (worker.current_load * 20.0)
        
        # PCIe Locality / NUMA (Simplified)
        if worker.capabilities.numa_node == task.execution.requirements.preferred_numa:
            score += 20.0
            
        return score

    async def _resolve_dependencies(self):
        task_ids = await self.queue.get_waiting_dependency_tasks()
        for task_id in task_ids:
            task = await self.queue.backend.get_task(task_id)
            if await self.queue.are_dependencies_met(task.metadata.dependencies):
                await self.queue.update_task_status(task_id, "PENDING")

    def stop(self):
        self._running = False