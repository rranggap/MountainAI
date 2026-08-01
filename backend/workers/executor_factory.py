from typing import Dict, Type, TYPE_CHECKING
from backend.workers.executor import TaskExecutor
from backend.workers.pipeline_executor import PipelineExecutor
from backend.workers.ai_executor import AIExecutor

if TYPE_CHECKING:
    from backend.workers.task import Task

class ExecutorFactory:
    _executors: Dict[type, TaskExecutor] = {}

    @classmethod
    def register(cls, task_type: type, executor: TaskExecutor, override: bool = False):
        if not override and task_type in cls._executors:
            raise ValueError(f"Executor for {task_type} already registered")
        cls._executors[task_type] = executor

    @classmethod
    def get_executor(cls, task: Task) -> TaskExecutor:
        executor = cls._executors.get(type(task))
        if not executor:
            raise ValueError(f"Unknown executor for task type: {type(task)}")
        return executor
