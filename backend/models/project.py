from pydantic import BaseModel
from typing import Optional
from datetime import date

class Project(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    status: str = "Planning"
