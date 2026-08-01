import inspect
from typing import Any, Type, TypeVar, get_type_hints, get_origin, get_args, Union, Dict
from backend.core.di.components.scope import Scope
from backend.core.di.components.types import ParameterMetadata, Lazy
from backend.core.di.components.cache import ResolverCache
from backend.core.di.components.metadata import MetadataBuilder

T = TypeVar("T")

class BaseResolver:
    _scopes: Dict[Type, Scope] = {}
    _provider = None

    @classmethod
    def _build_metadata(cls, target: Type):
        return MetadataBuilder.build(target)
