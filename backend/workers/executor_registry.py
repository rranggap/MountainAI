from typing import Dict, Type, Any
from backend.workers.executor import TaskExecutor

class ExecutorRegistry:
    _registry: Dict[str, Type[TaskExecutor]] = {}

    @classmethod
    def register(cls, worker_type: str, executor_class: Type[TaskExecutor]):
        cls._registry[worker_type] = executor_class

    @classmethod
    def get(cls, worker_type: str, **kwargs) -> TaskExecutor:
        executor_class = cls._registry.get(worker_type)
        if not executor_class:
            raise ValueError(f"Executor {worker_type} not registered")
        return executor_class(**kwargs)
