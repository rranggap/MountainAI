from typing import Set
from threading import RLock

class PipelineManager:
    def __init__(self):
        self._active_pipelines: Set[str] = set()
        self._lock = RLock()

    def register_pipeline(self, analysis_id: str):
        with self._lock:
            self._active_pipelines.add(analysis_id)

    def unregister_pipeline(self, analysis_id: str):
        with self._lock:
            self._active_pipelines.discard(analysis_id)

    @property
    def active_count(self) -> int:
        with self._lock:
            return len(self._active_pipelines)
