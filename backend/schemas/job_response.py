from pydantic import BaseModel
from datetime import datetime
from backend.worker.task import JobStatus

class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    progress: int
    created_at: datetime
    finished_at: datetime | None = None