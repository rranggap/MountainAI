from enum import Enum
from typing import Any, Optional

class ModelState(Enum):
    INITIALIZING = "initializing"
    LOADING = "initializing"
    READY = "ready"
    LOADED = "ready"
    FAILED = "failed"
    UNLOADING = "unloading"
    OFFLINE = "offline"

class ModelStatus:
    def __init__(
        self,
        status: ModelState,
        model_name: str = "unknown",
        load_time: float = 0.0,
        error: Optional[str] = None,
        **kwargs: Any
    ):
        self.status = status
        self.model_name = model_name
        self.load_time = load_time
        self.error = error
        for k, v in kwargs.items():
            setattr(self, k, v)

    def update(self, status: Optional[ModelState] = None, **kwargs: Any):
        if status is not None:
            self.status = status
        for k, v in kwargs.items():
            setattr(self, k, v)