from typing import Any, Dict, Type

class ProviderCache:
    def __init__(self):
        self._cache: Dict[Type, Any] = {}

    def get(self, cls_type: Type) -> Any:
        return self._cache.get(cls_type)

    def set(self, cls_type: Type, provider: Any):
        self._cache[cls_type] = provider

    def clear(self):
        self._cache.clear()