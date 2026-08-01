from dataclasses import dataclass
from typing import Any
from backend.workers.task import Task

@dataclass
class TaskCompletedEvent:
    task: Task
    result: Any