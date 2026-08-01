from pydantic import BaseModel

class Template(BaseModel):
    name: str
    content: str