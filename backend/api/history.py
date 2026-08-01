from fastapi import APIRouter
from ..models.history import History
from ..services.history_service import save_history, get_all_history

router = APIRouter(prefix="/api", tags=["History"])

@router.post("/history")
async def create_history(history: History):
    save_history(history)
    return {"message": "History saved"}

@router.get("/history")
async def list_history():
    return get_all_history()