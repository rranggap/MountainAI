import os
import shutil
import tempfile
from fastapi import APIRouter, BackgroundTasks, Request, UploadFile, File, Depends
from backend.workers.celery_app import process_yolo_task, process_whisper_task, cache_redis as redis_client
from backend.api.deps import get_current_user
from backend.core.storage import upload_file_to_s3

router = APIRouter()

@router.post("/analyze/video")
async def analyze_video(
    file: UploadFile = File(...),
    request: Request = None,
    current_user: dict = Depends(get_current_user)
):
    # Ambil Correlation ID dari request state (di-set oleh middleware main.py)
    correlation_id = getattr(request.state, "correlation_id", "unknown")
    
    # Save the uploaded file to a temporary location and upload to S3/MinIO
    suffix = os.path.splitext(file.filename)[1] or ".mp4"
    fd, tmp_path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(fd, 'wb') as tmp:
            shutil.copyfileobj(file.file, tmp)
        
        s3_uri = upload_file_to_s3(tmp_path, extension=suffix)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    # 1. Kirim tugas ke Celery (Non-blocking)
    yolo_task = process_yolo_task.delay(s3_uri)
    whisper_task = process_whisper_task.delay(s3_uri)
    
    # 2. Kembalikan respons instan ke User/Client (< 50ms)
    return {
        "message": "Video analysis queued successfully",
        "video_url": s3_uri,
        "yolo_task_id": yolo_task.id,
        "whisper_task_id": whisper_task.id
    }
