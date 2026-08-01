import logging
from typing import Any, Dict, List, Optional
from threading import Lock
from copy import deepcopy
from backend.ai.registry.model_repository import ModelRepository
from backend.ai.registry.status_repository import ModelStatusRepository
from backend.core.lifecycle.model_status import ModelStatus, ModelState

class ModelRegistry:
    _models = ModelRepository()
    _status = ModelStatusRepository()
    _lock = Lock()

    @classmethod
    def initialize(cls, name: str, status: ModelStatus):
        with cls._lock:
            if cls._status.get(name):
                return
            cls._status.update(name, status)

    @classmethod
    def set_model(cls, name: str, model: Any):
        with cls._lock:
            if not cls._status.get(name):
                raise KeyError(f"Model '{name}' not initialized.")
            cls._models.save(name, model)

    @classmethod
    def register(cls, name: str, model: Any, status: ModelStatus):
        with cls._lock:
            if cls._models.get(name):
                raise ValueError(f"Model '{name}' already registered.")
            cls._models.save(name, model)
            cls._status.update(name, status)

    @classmethod
    def update_status(cls, name: str, status: Optional[Any] = None, **kwargs) -> None:
        with cls._lock:
            current_status = cls._status.get(name)
            if not current_status:
                current_status = ModelStatus(status=ModelState.INITIALIZING)
                cls._status.update(name, current_status)
            
            if status is not None:
                current_status.status = status
            
            for k, v in kwargs.items():
                setattr(current_status, k, v)

    @classmethod
    def get_all_status(cls) -> Dict[str, ModelStatus]:
        with cls._lock:
            return deepcopy(cls._status._statuses)

    @classmethod
    def clear(cls) -> None:
        with cls._lock:
            cls._models._models.clear()
            cls._status._statuses.clear()

    @classmethod
    def get(cls, name: str) -> Any:
        with cls._lock:
            model = cls._models.get(name)
            if not model:
                raise KeyError(f"Model '{name}' not registered.")
            return model

    @classmethod
    def has(cls, name: str) -> bool:
        with cls._lock:
            return cls._models.get(name) is not None

    @classmethod
    def is_initialized(cls, name: str) -> bool:
        with cls._lock:
            return cls._status.get(name) is not None

    @classmethod
    def list_models(cls) -> List[str]:
        with cls._lock:
            return list(cls._models._models.keys())

    @classmethod
    def get_status(cls, name: str) -> Optional[ModelStatus]:
        with cls._lock:
            return cls._status.get(name)

    @classmethod
    def unregister(cls, name: str):
        with cls._lock:
            cls._models._models.pop(name, None)
            cls._status._statuses.pop(name, None)
