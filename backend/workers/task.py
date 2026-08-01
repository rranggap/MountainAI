import celery
import torch
import logging
import os

logger = logging.getLogger("mountainai.worker.task")

class AICustomTask(celery.Task):
    """
    Base Celery Task kustom untuk MountainAI yang menangani 
    pelacakan terdistribusi dan pembersihan VRAM GPU otomatis.
    """
    abstract = True

    def on_success(self, retval, task_id, args, kwargs):
        logger.info("Task %s berhasil diselesaikan. Membersihkan sumber daya...", task_id)
        self._cleanup_resources()
        super().on_success(retval, task_id, args, kwargs)

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error("Task %s gagal dengan error: %s. Membersihkan VRAM...", task_id, str(exc))
        # Pass the file path from args if it exists
        file_path = args[0] if args else None
        self._cleanup_resources(file_path)
        super().on_failure(exc, task_id, args, kwargs, einfo)

    def _cleanup_resources(self, file_path: str = None):
        """Membersihkan cache CUDA agar tidak terjadi Out Of Memory (OOM) dan menghapus file sementara."""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()
        
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            logger.info("File sementara %s berhasil dihapus.", file_path)
