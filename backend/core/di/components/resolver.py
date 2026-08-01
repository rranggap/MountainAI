import inspect
from threading import RLock
from typing import Any, Type, TypeVar, Dict, List, Callable
from backend.ai.container import AIContainer
from backend.core.di.components.scope import Scope
from backend.core.di.components.scope_manager import ScopeManager
from backend.core.di.components.metadata import MetadataBuilder
from backend.core.di.components.parameter_resolver import ParameterResolver
from backend.core.di.components.instance_factory import InstanceFactory

T = TypeVar("T")

class DependencyResolver:
    _provider = AIContainer
    _lock = RLock()

    @classmethod
    def provider(cls):
        return cls._provider

    @classmethod
    def set_provider(cls, provider: Any):
        cls._provider = provider

    @classmethod
    def register(cls, cls_type: Type[T], scope: Scope = Scope.SINGLETON):
        ScopeManager.register(cls_type, scope)

    @classmethod
    def register_factory(cls, cls_type: Type[T], factory: Callable[[], T]):
        ScopeManager.register_factory(cls_type, factory)

    @classmethod
    def resolve(cls, cls_type: Type[T], resolving: List[Type[Any]] | None = None) -> T:
        scope = ScopeManager.get_scope(cls_type)
        
        with cls._lock:
            cached = ScopeManager.find(cls_type, scope)
            if cached:
                return cached
        
        if resolving is None:
            resolving = []
            resolving = []

        if cls_type in resolving:
            chain = "\n ↓\n".join([t.__name__ for t in resolving])
            raise RuntimeError(f"Circular dependency detected\n\n{chain}\n ↓\n{cls_type.__name__}")

        resolving.append(cls_type)
        try:
            factory = ScopeManager.get_factory(cls_type)
            if factory:
                return factory()

            metadata = MetadataBuilder.build(cls_type)
            
            kwargs = {name: ParameterResolver.resolve_parameter(cls, name, meta, resolving) 
                      for name, meta in metadata.items() 
                      if not (meta.is_primitive and meta.default is inspect.Parameter.empty)}
                    
            instance = InstanceFactory.create(cls_type, kwargs)
            
            with cls._lock:
                ScopeManager.save(cls_type, scope, instance)
            return instance
        finally:
            resolving.pop()
