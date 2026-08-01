from fastapi import APIRouter
from celery.result import AsyncResult
from backend.workers.celery_app import celery_app

router = APIRouter()

@router.get("/{task_id}")
async def get_job_status(task_id: str):
    # Ambil status dari Redis Celery Backend
    task_result = AsyncResult(task_id, app=celery_app)
    
    response = {
        "task_id": task_id,
        "status": task_result.status, # PENDING, STARTED, SUCCESS, FAILURE
    }
    
    if task_result.ready():
        response["result"] = task_result.result
        
    return response