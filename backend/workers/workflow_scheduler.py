import asyncio
import logging
from typing import Any, List, Dict
from backend.workers.queue import TaskQueue
from backend.workers.dag_engine import DAGEngine, DAGNode
from backend.workers.task_repository import TaskRepository
from backend.workers.scheduling_policy import SchedulingPolicy

logger = logging.getLogger(__name__)

class WorkflowScheduler:
    def __init__(self, queue: TaskQueue, event_bus=None):
        self.queue = queue
        self.repository = TaskRepository(queue.backend)
        self.event_bus = event_bus
        self.dag_engine = DAGEngine(queue)
        self.policy = SchedulingPolicy(queue.metrics_registry)
        self._running = False
        self._notify_event = asyncio.Event()
        self._dispatch_lock = asyncio.Lock()

    async def start(self):
        self._running = True
        if self.event_bus:
            await self.event_bus.subscribe("task_enqueued", self._on_event)
            await self.event_bus.subscribe("task_completed", self._on_event)
        asyncio.create_task(self._run_loop())

    async def _on_event(self, event):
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

    async def _resolve_dependencies(self):
        task_ids = await self.repository.get_waiting_dependency_tasks()
        for task_id in task_ids:
            task = await self.repository.get_task(task_id)
            if await self.repository.are_dependencies_met(task.metadata.dependencies):
                await self.repository.update_status(task_id, "PENDING")

    async def _dispatch_tasks(self):
        task_ids = await self.repository.get_pending_tasks()
        if not task_ids:
            return

        # Use a lock to ensure sequential dispatching and snapshot updates
        async with self._dispatch_lock:
            for task_id in task_ids:
                snapshots = await self.queue.pool.get_stats()
                task = await self.repository.get_task(task_id)
                best_snapshot = await self.policy.select(snapshots, task.execution.requirements)
                
                if best_snapshot:
                    worker = await self.queue.pool.get_worker(best_snapshot.worker_id)
                    if worker:
                        await worker.dispatch(task)

    async def register_pipeline(self, pipeline_id: str, nodes: List[DAGNode]):
        for node in nodes:
            self.dag_engine.add_node(node)
        logger.info(f"Pipeline {pipeline_id} registered.")