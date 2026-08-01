import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.services.transcriber import extract_audio_and_transcribe

router = APIRouter()
logger = logging.getLogger(__name__)

_ALLOWED_EXTENSIONS: frozenset[str] = frozenset({".mp4", ".avi", ".mov", ".mkv", ".webm"})


@router.post("/api/transcribe")
async def transcribe_video_subtitles(file: UploadFile = File(...)):
    original_name = file.filename or "unknown"
    ext = Path(original_name).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'.",
        )

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}{ext}"
    temp_video_path = upload_dir / safe_name

    try:
        content = await file.read()
        temp_video_path.write_bytes(content)
        logger.info("Transcribe upload: %s (%d bytes)", safe_name, len(content))

        teks_subtitle = extract_audio_and_transcribe(str(temp_video_path))
        return {"status": "sukses", "subtitle": teks_subtitle}
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Transcription failed for %s", safe_name)
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if temp_video_path.exists():
            temp_video_path.unlink(missing_ok=True)
