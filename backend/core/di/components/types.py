from dataclasses import dataclass
from typing import Any, Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class ParameterMetadata:
    type: type
    default: Any
    is_primitive: bool


from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from backend.core.di.components.resolver import DependencyResolver

class Lazy(Generic[T]):
    def __init__(self, resolver: "DependencyResolver", cls_type: type):
        self._resolver = resolver
        self._cls_type = cls_type

    def __call__(self):
        return self._resolver.resolve(self._cls_type)