from typing import Any, Dict, Type

class ProviderRegistry:
    def __init__(self):
        self._providers: Dict[Type, Any] = {}

    def register(self, cls_type: Type, provider: Any):
        self._providers[cls_type] = provider

    def get(self, cls_type: Type) -> Any:
        return self._providers.get(cls_type)

    def unregister(self, cls_type: Type):
        if cls_type in self._providers:
            del self._providers[cls_type]