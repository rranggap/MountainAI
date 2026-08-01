from pydantic import BaseModel
from typing import Any, Generic, TypeVar

T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    success: bool
    message: str
    data: T | None = None
    error_code: str | None = None