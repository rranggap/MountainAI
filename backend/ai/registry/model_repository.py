from typing import Dict, Any

class ModelRepository:
    def __init__(self):
        self._models: Dict[str, Any] = {}

    def save(self, name: str, model: Any):
        self._models[name] = model

    def get(self, name: str) -> Any:
        return self._models.get(name)