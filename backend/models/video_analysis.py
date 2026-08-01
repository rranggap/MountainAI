from pydantic import BaseModel

class VideoAnalysis(BaseModel):
    gunung: str
    cuaca: str

    sunrise: bool
    camping: bool
    drone: bool
    air_terjun: bool

    # Sprint 7
    hook_score: int = 0
    fyp_score: int = 0
    caption: str = ""
    recommendations: list = []
    predicted_hook_score: int = 0
