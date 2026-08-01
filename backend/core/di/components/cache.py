from typing import Any, Dict, Type

class ResolverCache:
    def __init__(self):
        self._instance_cache: Dict[Type, Any] = {}
        self._request_cache: Dict[Type, Any] = {}

    def get_instance(self, cls_type: Type) -> Any:
        return self._instance_cache.get(cls_type)

    def set_instance(self, cls_type: Type, instance: Any):
        self._instance_cache[cls_type] = instance

    def get_request(self, cls_type: Type) -> Any:
        return self._request_cache.get(cls_type)

    def set_request(self, cls_type: Type, instance: Any):
        self._request_cache[cls_type] = instance

    def clear_request(self):
        self._request_cache.clear()

    def clear_instances(self):
        self._instance_cache.clear()

    def clear_all(self):
        self.clear_request()
        self.clear_instances()
