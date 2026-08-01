from backend.workers.task import Task
from backend.workers.task_models import TaskMetadata, TaskContext, TaskExecution, TaskResult

class ShutdownTask(Task):
    def __init__(self):
        super().__init__(
            metadata=TaskMetadata(id="SYSTEM_SHUTDOWN", name="SHUTDOWN"),
            context=TaskContext(),
            execution=TaskExecution(),
            result=TaskResult(),
            payload={}
        )