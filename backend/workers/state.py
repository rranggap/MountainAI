from enum import Enum, auto

class WorkerState(Enum):
    IDLE = auto()
    RUNNING = auto()
    RETRYING = auto()
    STOPPED = auto()
    FAILED = auto()
