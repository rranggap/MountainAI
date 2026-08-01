import asyncio
import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from backend.dependencies import get_video_analyzer_service
from backend.services.video_analyzer_service import VideoAnalyzerService

router = APIRouter(prefix="/video", tags=["video"])
logger = logging.getLogger("mountain_ai")

_ALLOWED_EXTENSIONS: frozenset[str] = frozenset({".mp4", ".avi", ".mov", ".mkv", ".webm"})
_MAX_FILE_SIZE: int = 500 * 1024 * 1024  # 500 MB


@router.post("/analyze")
async def analyze_video(
    file: UploadFile = File(...),
    service: VideoAnalyzerService = Depends(get_video_analyzer_service),
):
    logger.info("Video analyze endpoint called")

    # Validate extension
    original_name = file.filename or "unknown"
    ext = Path(original_name).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(_ALLOWED_EXTENSIONS)}",
        )

    # Safe temp filename (no path traversal)
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}{ext}"
    file_path = upload_dir / safe_name

    try:
        # Read with size limit
        content = await file.read()
        if len(content) > _MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max {_MAX_FILE_SIZE // (1024 * 1024)} MB.",
            )

        file_path.write_bytes(content)
        logger.info("Upload saved: %s (%d bytes)", safe_name, len(content))

        result = await asyncio.get_running_loop().run_in_executor(
            None, service.analyze, str(file_path)
        )

        return {
            "success": True,
            "message": "Video berhasil dianalisis",
            "metadata": result["metadata"],
            "vision": result["vision"],
            "analysis": result["analysis"],
            "objects": result["objects"],
            "frames": result["frames"],
            "ocr": result["ocr"],
            "recommendation": result.get("recommendation"),
        }
    except HTTPException:
        raise
    except Exception:
        logger.exception("Video analysis failed for %s", safe_name)
        raise HTTPException(status_code=500, detail="Video analysis failed")
    finally:
        if file_path.exists():
            file_path.unlink(missing_ok=True)
