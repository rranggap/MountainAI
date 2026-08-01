from datetime import datetime, UTC
from pydantic import BaseModel, Field

class RecommendationResult(BaseModel):
    recommendations: list[str]
    predicted_hook_score: float
    provider: str
    model: str
    latency: float
    prompt: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    cached: bool = False
