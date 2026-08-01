from typing import Any, Dict, List, Optional
from collections import defaultdict
from backend.workers.worker import Worker
from backend.workers.scheduler import ResourceScheduler

class Dispatcher:
    def __init__(self, resource_scheduler: ResourceScheduler):
        self.workers_by_type: Dict[str, List[Worker]] = defaultdict(list)
        self.resource_scheduler = resource_scheduler

    def register_worker(self, worker: Worker):
        if worker.capabilities and worker.capabilities.supported_tasks:
            for task_type in worker.capabilities.supported_tasks:
                self.workers_by_type[task_type].append(worker)

    def unregister_worker(self, worker: Worker):
        for task_type in self.workers_by_type:
            if worker in self.workers_by_type[task_type]:
                self.workers_by_type[task_type].remove(worker)

    async def dispatch(self, task: Any, requirements: dict) -> bool:
        task_type = requirements.get("task_type")
        candidates = self.workers_by_type.get(task_type, [])
        
        # Filter idle workers
        idle_workers = [w for w in candidates if w._is_idle]
        
        if not idle_workers:
            return False

        # Use ResourceScheduler to score and pick best worker
        best_worker = self.resource_scheduler.score_worker(idle_workers, requirements)
        
        if best_worker:
            await best_worker.dispatch(task)
            return True
            
        return False