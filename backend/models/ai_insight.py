from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class AIInsight(BaseModel):
    text: str
    provider: str
    model: str
    latency: float
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    finish_reason: Optional[str] = None
    response_id: Optional[str] = None
    created_at: datetime = datetime.now()
    cost: Optional[float] = None