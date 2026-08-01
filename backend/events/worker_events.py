from dataclasses import dataclass
from typing import Optional

@dataclass
class WorkerEvent:
    worker_id: int

@dataclass
class WorkerPaused(WorkerEvent): pass

@dataclass
class WorkerResumed(WorkerEvent): pass

@dataclass
class WorkerRestarted(WorkerEvent): pass

@dataclass
class ExecutorStarted(WorkerEvent):
    task_id: str

@dataclass
class ExecutorFinished(WorkerEvent):
    task_id: str

@dataclass
class ExecutorFailed(WorkerEvent):
    task_id: str
    error: str

@dataclass
class CircuitOpened(WorkerEvent):
    provider: str

@dataclass
class CircuitClosed(WorkerEvent):
    provider: str

@dataclass
class ScalingUp(WorkerEvent):
    new_count: int

@dataclass
class ScalingDown(WorkerEvent):
    new_count: int