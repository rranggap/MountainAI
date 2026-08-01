from enum import Enum, auto
from typing import Set, Dict

class TaskStatus(Enum):
    CREATED = auto()
    QUEUED = auto()
    WAITING_DEPENDENCY = auto()
    READY = auto()
    DISPATCHED = auto()
    RUNNING = auto()
    HEARTBEAT = auto()
    COMPLETED = auto()
    FAILED = auto()
    ARCHIVED = auto()
    LEASE_EXPIRED = auto()
    REQUEUED = auto()

class TaskStateMachine:
    _TRANSITIONS: Dict[TaskStatus, Set[TaskStatus]] = {
        TaskStatus.CREATED: {TaskStatus.QUEUED, TaskStatus.WAITING_DEPENDENCY},
        TaskStatus.QUEUED: {TaskStatus.READY, TaskStatus.FAILED},
        TaskStatus.WAITING_DEPENDENCY: {TaskStatus.READY, TaskStatus.FAILED},
        TaskStatus.READY: {TaskStatus.DISPATCHED, TaskStatus.FAILED},
        TaskStatus.DISPATCHED: {TaskStatus.RUNNING, TaskStatus.FAILED},
        TaskStatus.RUNNING: {TaskStatus.HEARTBEAT, TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.LEASE_EXPIRED},
        TaskStatus.HEARTBEAT: {TaskStatus.RUNNING, TaskStatus.COMPLETED, TaskStatus.FAILED},
        TaskStatus.LEASE_EXPIRED: {TaskStatus.REQUEUED},
        TaskStatus.REQUEUED: {TaskStatus.READY},
        TaskStatus.COMPLETED: {TaskStatus.ARCHIVED},
        TaskStatus.FAILED: {TaskStatus.QUEUED, TaskStatus.ARCHIVED},
        TaskStatus.ARCHIVED: set(),
    }

    @classmethod
    def validate_transition(cls, current: TaskStatus, next_status: TaskStatus) -> bool:
        return next_status in cls._TRANSITIONS.get(current, set())