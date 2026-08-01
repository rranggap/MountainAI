from dataclasses import dataclass, field
from typing import Any, Dict, Optional
from datetime import datetime
from enum import Enum

class TaskStatus(Enum):
    CREATED = "CREATED"
    QUEUED = "QUEUED"
    WAITING_DEPENDENCY = "WAITING_DEPENDENCY"
    READY = "READY"
    DISPATCHED = "DISPATCHED"
    RUNNING = "RUNNING"
    HEARTBEAT = "HEARTBEAT"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"
    FAILED = "FAILED"

@dataclass
class TaskMetadata:
    id: str
    name: str
    base_priority: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    dependencies: list[str] = field(default_factory=list)
    dag_id: Optional[str] = None
    aging_factor: float = 1.0 / 3600
    updated_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def priority(self) -> float:
        age_seconds = (datetime.utcnow() - self.created_at).total_seconds()
        return self.base_priority + (age_seconds * self.aging_factor)

@dataclass
class TaskContext:
    user_id: Optional[str] = None
    trace_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

from backend.workers.executor_requirements import ExecutorRequirements

@dataclass
class TaskExecution:
    retry_count: int = 0
    max_retries: int = 3
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    timeout: int = 300
    run_at: datetime = field(default_factory=datetime.utcnow)
    requirements: ExecutorRequirements = field(default_factory=ExecutorRequirements)

@dataclass
class TaskResult:
    status: TaskStatus = TaskStatus.CREATED
    result: Any = None
    error: Optional[str] = None
    finished_at: Optional[datetime] = None

@dataclass
class Task:
    metadata: TaskMetadata
    context: TaskContext
    execution: TaskExecution
    result: TaskResult
    payload: Dict[str, Any]