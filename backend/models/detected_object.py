from pydantic import BaseModel

class DetectedObject(BaseModel):
    label: str
    confidence: float