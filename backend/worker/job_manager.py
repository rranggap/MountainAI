import uuid
from pathlib import Path
from typing import Dict
from threading import RLock
from backend.worker.task import AnalysisJob, JobStatus

class JobManager:
    def __init__(self):
        self.jobs: Dict[str, AnalysisJob] = {}
        self._lock = RLock()

    def submit(self, video_path: str) -> str:
        job_id = str(uuid.uuid4())
        job = AnalysisJob(id=job_id, video_path=Path(video_path))
        with self._lock:
            self.jobs[job_id] = job
        return job_id

    def get(self, job_id: str) -> AnalysisJob | None:
        with self._lock:
            return self.jobs.get(job_id)

    def update_status(self, job_id: str, status: JobStatus, progress: int = 0):
        with self._lock:
            job = self.jobs.get(job_id)
            if job:
                job.status = status
                job.progress = progress
