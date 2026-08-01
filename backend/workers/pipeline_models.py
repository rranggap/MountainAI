from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime

class PipelineStatus(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

@dataclass
class PipelineState:
    pipeline_id: str
    version: str = "1.0.0"
    status: PipelineStatus = PipelineStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    tasks: Dict[str, str] = field(default_factory=dict)  # task_id: status
    metadata: Dict = field(default_factory=dict)

    def update_task(self, task_id: str, status: str):
        self.tasks[task_id] = status
        self.updated_at = datetime.utcnow()
        self._recalculate_status()

    def _recalculate_status(self):
        statuses = set(self.tasks.values())
        if "FAILED" in statuses:
            self.status = PipelineStatus.FAILED
        elif all(s == "COMPLETED" for s in statuses):
            self.status = PipelineStatus.COMPLETED
        elif "RUNNING" in statuses or "PENDING" in statuses:
            self.status = PipelineStatus.RUNNING