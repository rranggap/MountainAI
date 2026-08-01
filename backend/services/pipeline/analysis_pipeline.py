from celery import chord
from backend.workers.celery_app import celery_app, cleanup_temp_file, _yolo_loader, _whisper_loader, cache_redis, CACHE_TTL_SECONDS
import logging
import torch
import json
import os
import redis
from backend.workers.task import AICustomTask
from backend.services.pipeline.internal.pipeline_context import PipelineContext

logger = logging.getLogger("mountainai.pipeline")

class AnalysisPipeline:
    def __init__(self):
        pass

    def run(self, context: PipelineContext):
        # Placeholder for now, will implement actual logic later
        # For now, just return a dummy result
        return {"status": "success", "analysis_id": context.analysis_id, "results": "dummy_results"}


def dispatch_multimodal_pipeline(
    video_path: str,
    correlation_id: str,
    yolo_loader,
    whisper_loader,
    cache_redis,
    cache_ttl_seconds,
    celery_app,
    cleanup_temp_file_task,
    task_obj
):
    """
    Memicu pipeline analisis multimodal menggunakan Celery Chord.
    """
    # 1. Definisikan tugas paralel (Header)
    header_tasks = [
        process_yolo_task.s(video_path=video_path, file_hash=correlation_id),
        process_whisper_task.s(audio_path=video_path, file_hash=correlation_id)
    ]

    # 2. Definisikan tugas penutup (Callback) yang menerima hasil dari header
    callback_task = cleanup_temp_file_task.s(video_path=video_path)

    # 3. Eksekusi Chord (Header berjalan paralel -> Callback berjalan otomatis)
    workflow = chord(header_tasks)(callback_task)
    
    return workflow.id

@celery_app.task(
    bind=True,
    base=AICustomTask,
    name="process_yolo_task",
    max_retries=3,
    default_retry_delay=10
)
def process_yolo_task(self, video_path: str, file_hash: str = ""):
    """Task asinkron untuk analisis YOLO pada video."""
    local_path = video_path
    is_s3 = video_path.startswith("s3://")
    try:
        if is_s3:
            import tempfile
            from backend.core.storage import download_file_from_s3
            
            suffix = os.path.splitext(video_path)[1] or ".mp4"
            fd, local_path = tempfile.mkstemp(suffix=suffix)
            os.close(fd)
            logger.info("Downloading S3 file %s to temp local path %s", video_path, local_path)
            download_file_from_s3(video_path, local_path)

        logger.info("Memulai inferensi YOLO untuk file: %s", local_path)
        if _yolo_loader is None or _yolo_loader.model is None:
            raise ValueError("YOLO model not loaded")

        result = _yolo_loader.predict(local_path)

        # Konversi result ke dict agar bisa di-serialize JSON
        result_data = result.model_dump() if hasattr(result, "model_dump") else str(result)

        # Simpan hasil ke Semantic Cache Redis (TTL 7 hari)
        if file_hash:
            cache_key = f"mountain_ai:cache:yolo:{file_hash}"
            cache_redis.setex(
                name=cache_key,
                time=CACHE_TTL_SECONDS,
                value=json.dumps(result_data),
            )
            logger.info("YOLO result cached: %s (TTL: %ds)", cache_key, CACHE_TTL_SECONDS)

        return {"status": "success", "result": result_data}
        
    except (ConnectionError, TimeoutError, redis.exceptions.ConnectionError, redis.exceptions.TimeoutError) as exc:
        countdown_time = 2 ** self.request.retries * 5  # 5s, 10s, 20s
        logger.warning(
            "Gangguan transien terdeteksi pada YOLO task. "
            "Percobaan ulang ke-%d/%d dalam %d detik...",
            self.request.retries + 1,
            self.max_retries,
            countdown_time
        )
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        raise self.retry(exc=exc, countdown=countdown_time)
        
    except Exception as exc:
        logger.exception("Kesalahan fatal pada task YOLO: %s", str(exc))
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        raise exc
    finally:
        if is_s3 and os.path.exists(local_path):
            try:
                os.remove(local_path)
                logger.info("Temporary local file deleted: %s", local_path)
            except Exception as e:
                logger.error("Failed to delete temporary local file %s: %s", local_path, e)


@celery_app.task(
    bind=True,
    base=AICustomTask,
    name="process_whisper_task",
    max_retries=3,
    default_retry_delay=10
)
def process_whisper_task(self, audio_path: str, file_hash: str = ""):
    """Task asinkron untuk transkripsi Whisper pada audio."""
    local_path = audio_path
    is_s3 = audio_path.startswith("s3://")
    try:
        if is_s3:
            import tempfile
            from backend.core.storage import download_file_from_s3
            
            suffix = os.path.splitext(audio_path)[1] or ".mp4"
            fd, local_path = tempfile.mkstemp(suffix=suffix)
            os.close(fd)
            logger.info("Downloading S3 file %s to temp local path %s", audio_path, local_path)
            download_file_from_s3(audio_path, local_path)

        logger.info("Memulai transkripsi Whisper untuk file: %s", local_path)
        if _whisper_loader is None or _whisper_loader.model is None:
            raise ValueError("Whisper model not loaded")

        # Gunakan model global untuk transkripsi
        result = _whisper_loader.predict(local_path)

        result_data = {
            "text": result.get("text", ""),
            "segments": [
                {
                    "start": seg.get("start"),
                    "end": seg.get("end"),
                    "text": seg.get("text", ""),
                }
                for seg in result.get("segments", [])
            ],
        }

        # Simpan hasil ke Semantic Cache Redis (TTL 7 hari)
        if file_hash:
            cache_key = f"mountain_ai:cache:whisper:{file_hash}"
            cache_redis.setex(
                name=cache_key,
                time=CACHE_TTL_SECONDS,
                value=json.dumps(result_data),
            )
            logger.info("Whisper result cached: %s (TTL: %ds)", cache_key, CACHE_TTL_SECONDS)

        return {"status": "success", "result": result_data}
        
    except (ConnectionError, TimeoutError, redis.exceptions.ConnectionError, redis.exceptions.TimeoutError) as exc:
        countdown_time = 2 ** self.request.retries * 5  # 5s, 10s, 20s
        logger.warning(
            "Gangguan transien terdeteksi pada Whisper task. "
            "Percobaan ulang ke-%d/%d dalam %d detik...",
            self.request.retries + 1,
            self.max_retries,
            countdown_time
        )
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        raise self.retry(exc=exc, countdown=countdown_time)
        
    except Exception as exc:
        logger.exception("Kesalahan fatal pada task Whisper: %s", str(exc))
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        raise exc
    finally:
        if is_s3 and os.path.exists(local_path):
            try:
                os.remove(local_path)
                logger.info("Temporary local file deleted: %s", local_path)
            except Exception as e:
                logger.error("Failed to delete temporary local file %s: %s", local_path, e)
