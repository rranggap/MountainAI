from enum import Enum, auto

class ExecutorType(Enum):
    AI = auto()
    PIPELINE = auto()
    LLM = auto()
    GPU = auto()
    DEFAULT = auto()