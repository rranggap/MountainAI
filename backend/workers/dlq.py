import logging
from typing import List
from backend.workers.task import Task

logger = logging.getLogger(__name__)

class DeadLetterQueue:
    def __init__(self):
        self._storage: List[Task] = []

    def push(self, task: Task):
        logger.error("Task %s moved to DLQ", task.id)
        self._storage.append(task)

    def pop_all(self) -> List[Task]:
        tasks = self._storage.copy()
        self._storage.clear()
        return tasks

    def peek(self, index: int) -> Task:
        return self._storage[index]

    def remove(self, index: int):
        self._storage.pop(index)

    def clear(self):
        self._storage.clear()

    async def replay(self, queue, index: int):
        task = self._storage.pop(index)
        await queue.enqueue(task)

    def size(self) -> int:
        return len(self._storage)
