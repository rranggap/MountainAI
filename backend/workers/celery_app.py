import logging
import os
import json
from celery import Celery, chord
import redis
import torch

from backend.workers.task import AICustomTask
from backend.ai.loaders.loader_factory import LoaderFactory

logger = logging.getLogger(__name__)

# --- Inisialisasi Celery App ---
# broker: Redis DB 1 (penerima pesan/task queue)
# backend: Redis DB 2 (penyimpan hasil task)
celery_app = Celery(
    "mountain_ai_workers",
    broker="redis://localhost:6379/1",
    backend="redis://localhost:6379/2",
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    result_expires=3600,  # Hasil task expire setelah 1 jam
    worker_max_tasks_per_child=100,  # Restart worker child setelah 100 task (mencegah memory leak)
)

# --- Redis Client Sinkron untuk Cache (dipakai oleh Celery Worker) ---
cache_redis = redis.Redis.from_url("redis://localhost:6379/1", decode_responses=True)
CACHE_TTL_SECONDS = 604800  # 7 Hari

# --- GLOBAL MODEL LOADING (Hanya dipanggil sekali saat worker start) ---
# Model di-load di tingkat modul agar tetap di VRAM selama worker hidup.
# Jika di-load di dalam fungsi task, GPU akan kehabisan VRAM (OOM).

_yolo_loader = None
_whisper_loader = None

def _load_models():
    """Load model YOLO dan Whisper ke VRAM GPU sekali saat worker start."""
    global _yolo_loader, _whisper_loader

    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info("Memuat model ke %s...", device.upper())

    try:
        _yolo_loader = LoaderFactory.get_loader("yolo", model_path="yolov8m.pt", device=device)
        _yolo_loader.load_model()
        logger.info("YOLO model berhasil dimuat ke %s", device)
    except Exception as e:
        logger.error("Gagal memuat YOLO model: %s", e)

    try:
        _whisper_loader = LoaderFactory.get_loader("whisper", model_path="base", device=device)
        _whisper_loader.load_model()
        logger.info("Whisper model berhasil dimuat ke %s", device)
    except Exception as e:
        logger.error("Gagal memuat Whisper model: %s", e)

    logger.info("Semua model berhasil dimuat!")

# Load model saat modul diimpor oleh Celery worker
_load_models()


# --- CELERY TASKS ---

@celery_app.task(bind=True, name="process_yolo_task")
def process_yolo_task(self, video_path: str):
    """Task asinkron untuk analisis YOLO"""
    try:
        # Panggil model global yang sudah ada di VRAM
        # result = yolo_model.analyze(video_path)
        return {"status": "success", "result": "YOLO analysis data..."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@celery_app.task(bind=True, name="process_whisper_task")
def process_whisper_task(self, audio_path: str):
    """Task asinkron untuk transkripsi Whisper"""
    try:
        # Panggil model global yang sudah ada di VRAM
        # result = whisper_model.transcribe(audio_path)
        return {"status": "success", "result": "Whisper transcription data..."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@celery_app.task(
    bind=True,
    base=AICustomTask,
    name="dispatch_multimodal_pipeline",
    max_retries=3,
    default_retry_delay=10
)
def dispatch_multimodal_pipeline_task(self, video_path: str, correlation_id: str = None):
    """
    Task asinkron untuk mendispatch pipeline analisis multimodal (YOLO + Whisper).
    """
    # Impor lokal di sini memutus rantai circular import
    from backend.services.pipeline.analysis_pipeline import dispatch_multimodal_pipeline

    return dispatch_multimodal_pipeline(
        video_path=video_path,
        correlation_id=correlation_id,
        yolo_loader=_yolo_loader,
        whisper_loader=_whisper_loader,
        cache_redis=cache_redis,
        cache_ttl_seconds=CACHE_TTL_SECONDS,
        celery_app=celery_app,
        cleanup_temp_file_task=cleanup_temp_file,
        task_obj=self # Pass the Celery task object for retries and logging
    )



@celery_app.task(name="cleanup_temp_file", base=AICustomTask)
def cleanup_temp_file(results, video_path: str):
    """
    Callback task: Dipanggil otomatis setelah semua task dalam chord selesai.
    Menghapus file video sementara dari disk untuk mencegah kebocoran ruang penyimpanan.

    Format respons yang dikembalikan ke klien:
        {
            "status": "success",
            "message": "Pipeline completed",
            "yolo_result": { ... },     # Hasil YOLO (bukan array)
            "whisper_result": { ... },   # Hasil Whisper (bukan array)
        }

    Args:
        results: List hasil dari task YOLO dan Whisper (diberikan otomatis oleh chord).
                 results[0] = YOLO result, results[1] = Whisper result.
        video_path: Path file sementara yang akan dihapus.
    """
    if os.path.exists(video_path):
        try:
            os.remove(video_path)
            logger.info("File sementara dihapus: %s", video_path)
        except Exception as cleanup_error:
            logger.error("Gagal menghapus file %s: %s", video_path, cleanup_error)
    else:
        logger.warning("File sementara tidak ditemukan (sudah dihapus?): %s", video_path)

    # Format respons agar frontend mudah mengakses hasil per-model
    yolo_result = results[0] if len(results) > 0 else None
    whisper_result = results[1] if len(results) > 1 else None

    return {
        "status": "success",
        "message": "Pipeline completed",
        "yolo_result": yolo_result,
        "whisper_result": whisper_result,
    }


# --- CELERY BEAT: Safety Net Periodic Cleanup ---
# Jaring pengaman untuk file sementara yang tidak terhapus
# (misalnya jika worker crash di tengah chord).

STALE_FILE_MAX_AGE_SECONDS = 86400  # 24 jam

celery_app.conf.beat_schedule = {
    "cleanup-stale-temp-files": {
        "task": "cleanup_stale_temp_files",
        "schedule": 3600.0,  # Jalankan setiap 1 jam
    },
}


@celery_app.task(name="cleanup_stale_temp_files", base=AICustomTask)
def cleanup_stale_temp_files():
    """
    Safety net: Hapus file sementara di temp/uploads/ yang usianya > 24 jam.
    Dijalankan periodik oleh Celery Beat sebagai jaring pengaman
    jika cleanup_temp_file callback gagal tereksekusi (misal worker crash).

    Jalankan Celery Beat:
        celery -A backend.workers.celery_app beat --loglevel=info
    """
    import time
    from pathlib import Path

    temp_dir = Path("temp/uploads")
    if not temp_dir.exists():
        return {"status": "skipped", "message": "temp/uploads/ not found"}

    now = time.time()
    deleted = []
    errors = []

    for file_path in temp_dir.iterdir():
        if not file_path.is_file():
            continue
        file_age = now - file_path.stat().st_mtime
        if file_age > STALE_FILE_MAX_AGE_SECONDS:
            try:
                file_path.unlink()
                deleted.append(str(file_path))
                logger.info("Stale file dihapus: %s (usia: %.0f jam)", file_path, file_age / 3600)
            except Exception as e:
                errors.append({"file": str(file_path), "error": str(e)})
                logger.error("Gagal menghapus stale file %s: %s", file_path, e)

    return {
        "status": "success",
        "deleted_count": len(deleted),
        "deleted_files": deleted,
        "errors": errors,
    }
