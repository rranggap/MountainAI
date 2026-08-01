from pydantic import BaseModel
from typing import List

class OCRFrameResult(BaseModel):
    frame: str
    text: List[str]

class OCRResult(BaseModel):
    summary: List[str]
    frames: List[OCRFrameResult]