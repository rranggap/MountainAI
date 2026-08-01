from typing import List, Optional, Any
from backend.workers.worker import Worker
from backend.workers.capability_models import WorkerCapability
from backend.workers.executor_registry import ExecutorRegistry

class WorkerFactory:
    @staticmethod
    def create(
        worker_id: int,
        queue: Any,
        worker_type: str,
        supported_tasks: List[str],
        supported_models: List[str],
        gpu_enabled: bool = False,
        vram_gb: float = 0.0,
        **executor_kwargs
    ) -> Worker:
        capabilities = WorkerCapability(
            gpu=gpu_enabled,
            vram_gb=vram_gb,
            supported_tasks=supported_tasks,
            supported_models=supported_models
        )
        
        executor = ExecutorRegistry.get(worker_type, **executor_kwargs)
        
        return Worker(
            worker_id=worker_id,
            queue=queue,
            executor=executor,
            capabilities=capabilities
        )