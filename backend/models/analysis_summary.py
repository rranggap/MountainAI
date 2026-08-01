from typing import List
from pydantic import BaseModel

class AnalysisSummary(BaseModel):
    video_score: float
    hook_score: float
    editing_score: float
    visual_score: float
    recommendations: List[str]
    fyp_potential: str