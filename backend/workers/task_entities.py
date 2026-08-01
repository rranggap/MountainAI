from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional, List
from pathlib import Path
from backend.workers.task_status import TaskStatus

@dataclass
class TaskMetadata:
    id: str
    executor_type: str
    priority: int = 0
    run_at: Optional[datetime] = None
    depends_on: Optional[str] = None
    timeout: float = 300.0
    created_at: datetime = field(default_factory=datetime.utcnow)

@dataclass
class TaskContext:
    owner: str
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)

@dataclass
class TaskExecution:
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0
    retry_count: int = 0
    claimed_until: Optional[datetime] = None

@dataclass
class TaskResult:
    result: Any = None
    error: Optional[str] = None
    finished_at: Optional[datetime] = None