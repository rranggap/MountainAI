import inspect
from typing import Any, Dict, List, Type
from backend.core.di.components.types import ParameterMetadata, Lazy

class ParameterResolver:
    @classmethod
    def resolve_parameter(cls, resolver: Any, name: str, meta: ParameterMetadata, resolving: List[Type]) -> Any:
        if meta.is_primitive:
            if meta.default is not inspect.Parameter.empty:
                return meta.default
            raise RuntimeError(f"Cannot resolve primitive parameter '{name}' without default")

        if meta.type:
            origin = getattr(meta.type, "__origin__", None)
            if origin is Lazy:
                return Lazy(resolver, getattr(meta.type, "__args__", [None])[0])

            if resolver.provider().is_registered(meta.type):
                return resolver.provider().resolve(meta.type)
            
            if inspect.isclass(meta.type):
                if meta.default is not inspect.Parameter.empty:
                    return meta.default
                return resolver.resolve(meta.type, resolving)
            
            chain = " -> ".join([t.__name__ for t in resolving])
            raise RuntimeError(f"Dependency chain:\n{chain}\n\nCannot resolve parameter '{name}' (type {meta.type})")
        
        if meta.default is not inspect.Parameter.empty:
            return meta.default
        
        chain = " -> ".join([t.__name__ for t in resolving])
        raise RuntimeError(f"Dependency chain:\n{chain}\n\nCannot resolve parameter '{name}' (type unknown)")
