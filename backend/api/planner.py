from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.planner_service import generate_plan, generate_caption_service
from ..exceptions import AIError

router = APIRouter(prefix="/api", tags=["Planner"])

class PlannerRequest(BaseModel):
    gunung: str
    gaya: str
    fokus: str

class CaptionRequest(BaseModel):
    text: str

class PlannerResponse(BaseModel):
    title: str
    hook: str
    caption: str
    hashtags: list[str]

class CaptionResponse(BaseModel):
    content: str

@router.post("/planner", response_model=PlannerResponse)
async def planner(request: PlannerRequest):
    try:
        # Asumsi generate_plan mengembalikan dict yang sesuai dengan PlannerResponse
        return generate_plan(request)
    except AIError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/caption", response_model=CaptionResponse)
async def generate_caption(request: CaptionRequest):
    try:
        return {"content": generate_caption_service(request.text)}
    except AIError as e:
        raise HTTPException(status_code=500, detail=str(e))
