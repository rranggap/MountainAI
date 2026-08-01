import logging
import uuid
import threading
import time
from pathlib import Path
from typing import Dict, Any
from backend.services.pipeline.analysis_pipeline import AnalysisPipeline
from backend.services.pipeline.pipeline_context import PipelineContext, PipelineStatus
from backend.models.video_result import VideoResult

logger = logging.getLogger(__name__)

class AnalysisManager:
    STEP_PROGRESS = {
        "HashVideoStep": 5,
        "CacheCheckStep": 10,
        "MetadataStep": 20,
        "VisionStep": 45,
        "YOLOStep": 65,
        "OCRStep": 75,
        "ScoreStep": 85,
        "AIInsightStep": 95,
        "RepositorySaveStep": 98,
        "completed": 100,
    }

    def __init__(self, pipeline: AnalysisPipeline):
        from concurrent.futures import ThreadPoolExecutor
        self.pipeline = pipeline
        self.tasks: Dict[str, PipelineContext] = {}
        self.futures: Dict[str, Any] = {}
        self.lock = threading.Lock()
        self.ttl = 1800
        self.executor = ThreadPoolExecutor(max_workers=4)
        threading.Thread(target=self._cleanup_loop, daemon=True).start()

    def _cleanup_loop(self):
        while True:
            time.sleep(300)
            now = time.monotonic()
            with self.lock:
                expired = [aid for aid, ctx in self.tasks.items() 
                           if ctx.finished_at > 0 and (now - ctx.finished_at) > self.ttl]
                for aid in expired:
                    del self.tasks[aid]
                    self.futures.pop(aid, None)

    def create_task(self, video_path: Path) -> str:
        analysis_id = str(uuid.uuid4())
        context = PipelineContext(analysis_id=analysis_id, video_path=video_path, status=PipelineStatus.QUEUED)
        with self.lock:
            self.tasks[analysis_id] = context
        return analysis_id

    def start_task(self, analysis_id: str):
        with self.lock:
            context = self.tasks.get(analysis_id)
        if not context:
            raise ValueError(f"Task {analysis_id} not found")
        
        future = self.executor.submit(self.pipeline.run, context)
        future.add_done_callback(lambda f: self._finish_task(analysis_id, f))
        with self.lock:
            self.futures[analysis_id] = future

    def _finish_task(self, analysis_id: str, future):
        try:
            future.result()
        except Exception:
            logger.exception("Task %s failed", analysis_id)

    def get_statistics(self) -> Dict[str, int]:
        with self.lock:
            stats = {"running": 0, "queued": 0, "completed": 0, "failed": 0, "cached": 0}
            for ctx in self.tasks.values():
                if ctx.status == PipelineStatus.PROCESSING: stats["running"] += 1
                elif ctx.status == PipelineStatus.QUEUED: stats["queued"] += 1
                elif ctx.status == PipelineStatus.COMPLETED: stats["completed"] += 1
                elif ctx.status == PipelineStatus.FAILED: stats["failed"] += 1
                elif ctx.status == PipelineStatus.CACHED: stats["cached"] += 1
            return stats

    def cancel_task(self, analysis_id: str):
        with self.lock:
            context = self.tasks.get(analysis_id)
            if context:
                context.cancel()
                context.status = PipelineStatus.CANCELLED

    def get_status(self, analysis_id: str) -> Dict[str, Any]:
        with self.lock:
            context = self.tasks.get(analysis_id)
        if not context:
            return {"status": "not_found"}
        
        status = context.status
        if context.stopped:
            status = context.stop_reason.value
        
        return {
            "status": status.value if isinstance(status, PipelineStatus) else status,
            "step": context.current_step,
            "progress": self.STEP_PROGRESS.get(context.current_step, 0) if status == PipelineStatus.PROCESSING else (100 if status == PipelineStatus.COMPLETED else 0)
        }

    def get_result(self, analysis_id: str) -> VideoResult | None:
        context = self.tasks.get(analysis_id)
        return context.final_result if context else None

    def remove_task(self, analysis_id: str):
        with self.lock:
            if analysis_id in self.tasks:
                del self.tasks[analysis_id]
