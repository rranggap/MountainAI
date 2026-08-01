from typing import Any, Dict, Type, Optional
from backend.core.di.components.scope import Scope
from backend.core.di.components.cache import ResolverCache

class ScopeManager:
    _scopes: Dict[Type[Any], Scope] = {}
    _cache = ResolverCache()

    @classmethod
    def register(cls, cls_type: Type[Any], scope: Scope):
        cls._scopes[cls_type] = scope

    @classmethod
    def get_scope(cls, cls_type: Type[Any]) -> Scope:
        return cls._scopes.get(cls_type, Scope.SINGLETON)

    @classmethod
    def find(cls, cls_type: Type[Any], scope: Scope) -> Optional[Any]:
        if scope == Scope.SINGLETON:
            return cls._cache.get_instance(cls_type)
        if scope == Scope.REQUEST:
            return cls._cache.get_request(cls_type)
        return None

    @classmethod
    def save(cls, cls_type: Type[Any], scope: Scope, instance: Any):
        if scope == Scope.SINGLETON:
            cls._cache.set_instance(cls_type, instance)
        elif scope == Scope.REQUEST:
            cls._cache.set_request(cls_type, instance)
