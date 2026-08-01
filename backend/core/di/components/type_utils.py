from typing import Any
from backend.core.di.components.constants import BUILTIN_COLLECTIONS

def is_builtin_collection(origin: Any) -> bool:
    return origin in BUILTIN_COLLECTIONS