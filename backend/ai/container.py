from typing import Any, Type, Callable, Dict, TypeVar
from backend.core.di.components.resolver import DependencyResolver
from backend.core.di.components.scope import Scope

T = TypeVar("T")

class AIContainer:
    _instances: Dict[Type, Any] = {}

    @classmethod
    def register_singleton(cls, cls_type: Type[T], implementation: Type[T] = None):
        DependencyResolver.register(cls_type, Scope.SINGLETON)
        if implementation:
            cls._instances[cls_type] = DependencyResolver.resolve(implementation)

    @classmethod
    def register_transient(cls, cls_type: Type[T]):
        DependencyResolver.register(cls_type, Scope.TRANSIENT)

    @classmethod
    def register_factory(cls, cls_type: Type[T], factory: Callable[[], T]):
        DependencyResolver.register_factory(cls_type, factory)

    @classmethod
    def register_instance(cls, cls_type: Type[T], instance: T):
        cls._instances[cls_type] = instance

    @classmethod
    def resolve(cls, cls_type: Type[T]) -> T:
        if cls_type in cls._instances:
            return cls._instances[cls_type]
        return DependencyResolver.resolve(cls_type)

    # Extensions moved to ContainerExtensions
    pass
