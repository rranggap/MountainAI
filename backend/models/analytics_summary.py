from pydantic import BaseModel
from typing import List

class AnalyticsSummary(BaseModel):
    top_performing_format: str
    optimal_duration_range: str
    opening_strategy: str
    insights: List[str]