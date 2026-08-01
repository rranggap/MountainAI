from typing import Any, Type, Callable, TypeVar

T = TypeVar("T")

class ContainerExtensions:
    @staticmethod
    def decorate(container: Any, cls_type: Type[T], decorator: Callable[[T], T]):
        instance = container.resolve(cls_type)
        container.replace(cls_type, decorator(instance))

    @staticmethod
    def replace(container: Any, cls_type: Type[T], new_instance: T):
        container._instances[cls_type] = new_instance