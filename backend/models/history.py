from pydantic import BaseModel
from typing import Dict
from datetime import datetime

class History(BaseModel):
    project_id: int
    content: Dict[str, str]
    timestamp: datetime = datetime.now()