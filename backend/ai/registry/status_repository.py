from typing import Dict
from backend.core.lifecycle.model_status import ModelStatus

class ModelStatusRepository:
    def __init__(self):
        self._statuses: Dict[str, ModelStatus] = {}

    def update(self, name: str, status: ModelStatus):
        self._statuses[name] = status

    def get(self, name: str) -> ModelStatus:
        return self._statuses.get(name)