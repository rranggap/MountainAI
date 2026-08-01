from datetime import datetime
from pydantic import BaseModel, Field

class CaptionResult(BaseModel):
    caption: str
    hashtags: list[str]
    emoji: list[str]
    language: str
    provider: str
    model: str
    latency: float
    prompt: str | None = None
    created_at: datetime = Field(default_factory=datetime.now)
    cached: bool = False
