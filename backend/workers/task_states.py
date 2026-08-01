from enum import Enum, auto

class TaskState(Enum):
    CREATED = auto()
    QUEUED = auto()
    WAITING_DEPENDENCY = auto()
    READY = auto()
    DISPATCHED = auto()
    RUNNING = auto()
    HEARTBEAT = auto()
    COMPLETED = auto()
    ARCHIVED = auto()
    LEASE_EXPIRED = auto()
    REQUEUED = auto()
    CANCELLED = auto()
    TIMEOUT = auto()
    PAUSED = auto()
    RESUMED = auto()
    SKIPPED = auto()