from dataclasses import dataclass
from datetime import datetime

@dataclass
class WorkerEvent:
    worker_id: int
    timestamp: datetime = datetime.utcnow()

@dataclass
class WorkerStarted(WorkerEvent): pass

@dataclass
class WorkerStopped(WorkerEvent): pass

@dataclass
class WorkerTaskFailed(WorkerEvent):
    task_id: str
    error: str

@dataclass
class WorkerTaskRetried(WorkerEvent):
    task_id: str
    retries_left: int

@dataclass
class WorkerTaskProgress(WorkerEvent):
    task_id: str
    progress: float