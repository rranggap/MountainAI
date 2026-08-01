import inspect
import asyncio
from typing import Any, Type, TypeVar, get_type_hints, get_origin, get_args, Union, Dict, Generic
from functools import lru_cache
from backend.core.resolver import DependencyResolver, Scope, ParameterMetadata, Lazy

T = TypeVar("T")

from backend.core.base_resolver import BaseResolver
from backend.core.resolver import DependencyResolver, Scope, Lazy

class AsyncDependencyResolver(BaseResolver):
    _async_lock = asyncio.Lock()

    @classmethod
    def _get_metadata(cls, cls_type: Type) -> Dict[str, ParameterMetadata]:
        return cls._build_metadata(cls_type)

    @classmethod
    async def resolve_async(cls, cls_type: Type[T], resolving: list[type] | None = None) -> T:
        scope = cls._scopes.get(cls_type)
        if scope is None and cls._provider.is_registered(cls_type):
            scope = cls._provider.get_scope(cls_type)
        if scope is None:
            scope = Scope.SINGLETON
        
        if scope == Scope.SINGLETON:
            async with cls._async_lock:
                if cls_type in cls._instance_cache:
                    return cls._instance_cache[cls_type]
        elif scope == Scope.REQUEST:
            async with cls._async_lock:
                if cls_type in cls._request_instances:
                    return cls._request_instances[cls_type]

        if resolving is None:
            resolving = []

        if cls_type in resolving:
            chain = " -> ".join([t.__name__ for t in resolving])
            raise RuntimeError(f"Circular dependency detected:\n{chain} -> {cls_type.__name__}")

        resolving.append(cls_type)
        try:
            metadata = cls._get_metadata(cls_type)
            
            kwargs = {}
            for name, meta in metadata.items():
                if meta.is_primitive and meta.default is inspect.Parameter.empty:
                    continue
                
                if meta.is_primitive:
                    kwargs[name] = meta.default
                else:
                    origin = get_origin(meta.type)
                    if origin is Lazy:
                        kwargs[name] = Lazy(cls, get_args(meta.type)[0])
                    elif cls._provider.is_registered(meta.type):
                        if inspect.iscoroutinefunction(cls._provider.resolve_async):
                            kwargs[name] = await cls._provider.resolve_async(meta.type)
                        else:
                            kwargs[name] = cls._provider.resolve(meta.type)
                    else:
                        kwargs[name] = await cls.resolve_async(meta.type, resolving)
                    
            instance = cls_type(**kwargs)
            
            async with cls._async_lock:
                if scope == Scope.SINGLETON:
                    cls._instance_cache[cls_type] = instance
                elif scope == Scope.REQUEST:
                    cls._request_instances[cls_type] = instance
            return instance
        finally:
            resolving.pop()