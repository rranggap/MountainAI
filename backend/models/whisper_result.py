from pydantic import BaseModel

class WhisperResult(BaseModel):
    text: str
    language: str
    duration: float