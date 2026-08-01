from typing import List
from backend.workers.executor import TaskExecutor
from backend.workers.task import Task

class PipelineExecutor(TaskExecutor):
    def __init__(self, executors: List[TaskExecutor]):
        self.executors = executors

    async def execute(self, task: Task):
        for executor in self.executors:
            await executor.execute(task)