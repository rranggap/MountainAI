from pydantic import BaseModel
from typing import List

class FYPScore(BaseModel):
    total_score: int
    hook: int
    caption: int
    opening: int
    subtitle: int
    audio: int
    durasi: int
    saran: List[str]