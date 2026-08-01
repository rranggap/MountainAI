from typing import Any, Type, TypeVar, Protocol, runtime_checkable

T = TypeVar("T")

@runtime_checkable
class ProviderInterface(Protocol):
    @classmethod
    def is_registered(cls, cls_type: Type[Any]) -> bool:
        ...

    @classmethod
    def resolve(cls, cls_type: Type[T]) -> T:
        ...

    @classmethod
    async def resolve_async(cls, cls_type: Type[T]) -> T:
        return cls.resolve(cls_type)

    @classmethod
    def get_scope(cls, cls_type: Type[Any]) -> Any:
        ...
