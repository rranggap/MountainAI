from contextlib import contextmanager
import time
from typing import Generator, Any

class Profiler:
    def __init__(self, recorder: Any):
        self.recorder = recorder

    @contextmanager
    def track_step(self, analysis_id: str, step_name: str) -> Generator:
        start = time.perf_counter()
        try:
            yield
        finally:
            duration = time.perf_counter() - start
            self.recorder.record_step_duration(analysis_id, step_name, duration)
    
    def get_status(self):
        return "active"
