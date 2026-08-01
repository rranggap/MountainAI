import inspect
from functools import lru_cache
from typing import Any, Type, get_type_hints, get_origin, get_args, Union, Dict
from backend.core.di.components.types import ParameterMetadata
from backend.core.di.components.constants import PRIMITIVE_TYPES
from backend.core.di.components.type_utils import is_builtin_collection

class MetadataBuilder:
    @classmethod
    @lru_cache(maxsize=512)
    def build(cls, cls_type: Type) -> Dict[str, ParameterMetadata]:
        target = cls_type.__init__ if inspect.isclass(cls_type) else cls_type
        sig = inspect.signature(target)
        hints = get_type_hints(target)
        metadata = {}
        for name, param in sig.parameters.items():
            if name == "self" or param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                continue
            
            p_type = hints.get(name)
            origin = get_origin(p_type)
            if origin in (Union,):
                args = get_args(p_type)
                p_type = next((a for a in args if a is not type(None)), args[0])
            
            metadata[name] = ParameterMetadata(
                type=p_type,
                default=param.default,
                is_primitive=p_type in PRIMITIVE_TYPES or is_builtin_collection(origin)
            )
        return metadata
