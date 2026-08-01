import logging
import threading
import time
from backend.worker.task import JobStatus
from backend.services.analysis.video_analysis_service import VideoAnalysisService

logger = logging.getLogger(__name__)

class AnalysisWorker(threading.Thread):
    def __init__(self, job_manager, service: VideoAnalysisService):
        super().__init__(daemon=True)
        self.job_manager = job_manager
        self.service = service

    def run(self):
        while True:
            for job_id, job in self.job_manager.jobs.items():
                if job.status == JobStatus.PENDING:
                    self._process(job)
            time.sleep(1)

    def _process(self, job):
        try:
            job.status = JobStatus.RUNNING
            # Simplified progress simulation
            self.job_manager.update_status(job.id, JobStatus.RUNNING, 10)
            result = self.service.analyze(job.video_path)
            job.result = result
            self.job_manager.update_status(job.id, JobStatus.COMPLETED, 100)
        except Exception as e:
            logger.exception("Worker failed job %s", job.id)
            job.error = str(e)
            self.job_manager.update_status(job.id, JobStatus.FAILED, 0)