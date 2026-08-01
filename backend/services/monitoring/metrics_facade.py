from .metrics_recorder import MetricsRecorder
from .tracing_service import TracingService
from .profiler import Profiler
from .performance_counter import PerformanceCounter
from contextlib import contextmanager
from typing import Dict, Any

class MetricsFacade:
    def __init__(self, recorder: MetricsRecorder, tracing: TracingService, profiler: Profiler, counter: PerformanceCounter):
        self.recorder = recorder
        self.tracing = tracing
        self.profiler = profiler
        self.counter = counter

    async def get_summary(self) -> Dict[str, Any]:
        return {
            "recorder": self.recorder.get_status(),
            "tracing": self.tracing.get_status(),
            "profiler": self.profiler.get_status(),
            "counter": self.counter.get_status()
        }

    async def start_analysis(self, analysis_id: str, video_name: str):
        self.recorder.start_analysis(analysis_id, video_name)

    async def finish_analysis(self, analysis_id: str, status: str, error: str | None = None):
        self.recorder.finish_analysis(analysis_id, status, error)

    def stop(self):
        pass

    def record_failure(self, analysis_id: str, step_name: str, error: Exception):
        self.recorder.record_failure(analysis_id, step_name, error)

    @contextmanager
    def track_step(self, analysis_id: str, step_name: str):
        self.counter.increment(f"step_{step_name}_started")
        with self.tracing.start_span(step_name, {"analysis_id": analysis_id}):
            with self.profiler.track_step(analysis_id, step_name):
                try:
                    yield
                    self.counter.increment(f"step_{step_name}_success")
                except Exception as e:
                    self.counter.increment(f"step_{step_name}_failed")
                    raise e