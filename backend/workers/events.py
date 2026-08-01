from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import uuid4

@dataclass
class TaskEvent:
    event_id: str = field(default_factory=lambda: str(uuid4()))
    task_id: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class TaskCreated(TaskEvent): pass

@dataclass
class TaskQueued(TaskEvent): pass

@dataclass
class TaskStarted(TaskEvent): pass

@dataclass
class TaskCompleted(TaskEvent): pass

@dataclass
class TaskRetried(TaskEvent): pass

@dataclass
class TaskFailed(TaskEvent): pass

@dataclass
class WorkerEvent:
    event_id: str = field(default_factory=lambda: str(uuid4()))
    worker_id: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class WorkerRegistered(WorkerEvent): pass

@dataclass
class WorkerExpired(WorkerEvent): pass

@dataclass
class WorkerRecovered(WorkerEvent): pass

@dataclass
class WorkerBusy(WorkerEvent): pass

@dataclass
class WorkerIdle(WorkerEvent): pass