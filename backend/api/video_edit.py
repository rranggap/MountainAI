"""API endpoints untuk AI video editing dan rekomendasi."""

import asyncio
import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel

from backend.dependencies import get_video_analyzer_service, get_video_edit_service
from backend.services.video_analyzer_service import VideoAnalyzerService
from backend.services.video_edit_service import VideoEditService

router = APIRouter(prefix="/video/edit", tags=["video-edit"])
logger = logging.getLogger("mountain_ai")

_ALLOWED_EXTENSIONS = frozenset({".mp4", ".avi", ".mov", ".mkv", ".webm"})
_MAX_FILE_SIZE = 500 * 1024 * 1024


class RecommendationRequest(BaseModel):
    analysis: dict


class AutoEditRequest(BaseModel):
    selected_edits: list[str] | None = None


@router.post("/recommendations")
async def get_edit_recommendations(
    file: UploadFile = File(...),
    analyzer: VideoAnalyzerService = Depends(get_video_analyzer_service),
    editor: VideoEditService = Depends(get_video_edit_service),
):
    """Upload video, analisis, lalu dapatkan rekomendasi editing dari AI."""
    file_path = await _save_upload(file)
    try:
        loop = asyncio.get_running_loop()

        # Analisis video dulu
        analysis = await loop.run_in_executor(None, analyzer.analyze, str(file_path))

        # Dapatkan rekomendasi editing dari AI
        recs = await loop.run_in_executor(None, editor.get_recommendations, analysis)

        return {
            "success": True,
            "message": "Rekomendasi editing berhasil dibuat oleh AI",
            "analysis_summary": {
                "metadata": analysis.get("metadata", {}),
                "score": analysis.get("analysis", {}).get("score"),
                "objects_detected": list(analysis.get("objects", {}).get("summary", {}).keys()),
            },
            "recommendations": recs["recommendations"],
        }
    except Exception:
        logger.exception("Gagal membuat rekomendasi editing")
        raise HTTPException(status_code=500, detail="Gagal membuat rekomendasi editing")
    finally:
        if file_path.exists():
            file_path.unlink(missing_ok=True)


@router.post("/auto")
async def auto_edit_video(
    file: UploadFile = File(...),
    analyzer: VideoAnalyzerService = Depends(get_video_analyzer_service),
    editor: VideoEditService = Depends(get_video_edit_service),
):
    """Upload video, analisis, lalu auto-edit berdasarkan AI."""
    file_path = await _save_upload(file)
    try:
        loop = asyncio.get_running_loop()

        # Analisis
        analysis = await loop.run_in_executor(None, analyzer.analyze, str(file_path))

        # Auto-edit
        result = await loop.run_in_executor(
            None, editor.auto_edit, str(file_path), analysis, None
        )

        return {
            "success": result.get("success", False),
            "message": result.get("message", ""),
            "output_filename": result.get("output_filename"),
            "operations": result.get("operations", []),
            "recommendations": result.get("recommendations", []),
        }
    except Exception:
        logger.exception("Auto-edit gagal")
        raise HTTPException(status_code=500, detail="Auto-edit video gagal")
    finally:
        if file_path.exists():
            file_path.unlink(missing_ok=True)


async def _save_upload(file: UploadFile) -> Path:
    """Validasi dan simpan file upload."""
    name = file.filename or "unknown"
    ext = Path(name).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Tipe file '{ext}' tidak didukung.")

    content = await file.read()
    if len(content) > _MAX_FILE_SIZE:
        raise HTTPException(413, "File terlalu besar. Maks 500 MB.")

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    path = upload_dir / f"{uuid.uuid4().hex}{ext}"
    path.write_bytes(content)
    return path