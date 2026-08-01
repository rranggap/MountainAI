from enum import Enum
from dataclasses import dataclass

class PipelineStatus(Enum):
    RUNNING = "running"
    COMPLETED = "completed"
    FINISHED = "finished"
    FAILED = "failed"
    CANCELLED = "cancelled"
    CACHED = "cached"

class FailureReason(Enum):
    NONE = "none"
    CACHE = "cache"
    USER_CANCELLED = "user_cancelled"
    VALIDATION_FAILED = "validation_failed"
    ERROR = "error"
    TIMEOUT = "timeout"
    SHUTDOWN = "shutdown"