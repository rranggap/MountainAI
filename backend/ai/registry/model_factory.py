from typing import Any
from backend.ai.registry.model_registry import registry

class ModelFactory:
    @staticmethod
    def create_and_register(name: str, model_class: Any, *args, **kwargs) -> Any:
        """Instantiate model and register it."""
        model = model_class(*args, **kwargs)
        registry.register(name, model)
        return model