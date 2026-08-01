from pydantic import BaseModel

class Recommendation(BaseModel):
    priority: int
    title: str
    description: str