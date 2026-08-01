from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Generator, TypeVar, cast
from time import monotonic
import uuid
from threading import RLock
from contextlib import contextmanager
from backend.models.video_result import VideoResult
from backend.services.pipeline.pipeline_config import PipelineConfig
from backend.services.pipeline.internal.context_parts import ProgressContext, ResultStore, StateContext, ResultKey
from backend.services.pipeline.internal.state import PipelineStatus, FailureReason
from backend.services.pipeline.internal.events import log_pipeline_event, EventBus, PipelineEvent
from backend.services.pipeline.internal.snapshot import PipelineSnapshot
from backend.services.pipeline.internal.progress import ProgressStrategy

T = TypeVar("T")

class PipelineCancelled(Exception):
    def __init__(self, reason: FailureReason):
        self.reason = reason
        super().__init__(reason.value)

PipelineState = PipelineStatus

@dataclass(slots=True)
class PipelineContext:
    video_path: Path
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    config: PipelineConfig = field(default_factory=PipelineConfig)
    progress_strategy: ProgressStrategy | None = None
    progress: ProgressContext = field(default_factory=ProgressContext)
    result_store: ResultStore = field(default_factory=ResultStore)
    state_ctx: StateContext = field(default_factory=StateContext)

    @classmethod
    def create(cls, video_path: Path, config: PipelineConfig | None = None, total_steps: int = 0) -> "PipelineContext":
        ctx = cls(
            video_path=video_path,
            analysis_id=str(uuid.uuid4()),
            config=config or PipelineConfig(),
            progress_strategy=ProgressStrategy(total_steps) if total_steps > 0 else None
        )
        ctx.state_ctx.started_at = monotonic()
        ctx.state_ctx.state = PipelineState.RUNNING
        ctx.state_ctx.failure_reason = FailureReason.NONE
        return ctx
    video_hash: str | None = None
    cache_hit: bool = False
    current_step: str = ""
    _lock: RLock = field(default_factory=RLock)
    _step_started_at: float = 0.0
    _frozen: bool = False

    def __enter__(self) -> "PipelineContext":
        self.info("Pipeline context started")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.add_error(f"Pipeline failed: {exc_val}")
        else:
            self.finish(self.final_result or VideoResult())
        self.info("Pipeline context closed")

    def _check_frozen(self):
        if self._frozen:
            raise RuntimeError("Pipeline already finished")

    @property
    def stopped(self) -> bool:
        with self._lock:
            return self.failure_reason != FailureReason.NONE

    @property
    def successful(self) -> bool:
        return self.state == PipelineState.FINISHED

    @property
    def failed(self) -> bool:
        return self.state in (PipelineState.FAILED, PipelineState.CANCELLED)

    @property
    def current_step_duration(self) -> float:
        with self._lock:
            return monotonic() - self._step_started_at if self.current_step else 0.0

    @property
    def event_count(self) -> int:
        with self._lock:
            return len(self.events)

    def snapshot(self) -> PipelineSnapshot:
        with self._lock:
            elapsed = (self.finished_at - self.started_at) if self.finished_at is not None else (monotonic() - self.started_at)
            return PipelineSnapshot(
                id=self.analysis_id,
                status=self.state.value,
                step=self.current_step,
                progress=self.progress,
                message=self.progress_message,
                errors=list(self.errors),
                warnings=list(self.warnings),
                fps=0.0,
                elapsed=elapsed,
                eta=self.estimated_remaining,
            )

    def ensure_running(self):
        with self._lock:
            if self.failure_reason != FailureReason.NONE:
                raise PipelineCancelled(self.failure_reason)

    @property
    def duration(self) -> float:
        with self._lock:
            return self.finished_at - self.started_at if self.finished_at is not None else monotonic() - self.started_at

    def finish(self, result: VideoResult):
        with self._lock:
            if self.failure_reason != FailureReason.NONE:
                return
            if self.current_step:
                step = self.current_step
                duration = monotonic() - self._step_started_at
                self.current_step = ""
            else:
                step = None
            
            self.final_result = result
            self.state = PipelineState.FINISHED
            self.progress = 100.0
            self.finished_at = monotonic()
            self._frozen = True
        
        if step:
            self.log_event(f"Finished {step}", duration=duration, step=step)
        self.info("Pipeline finished")

    def stop(self, reason: FailureReason, message: str | None = None):
        with self._lock:
            step = self.current_step
            if step:
                duration = monotonic() - self._step_started_at
                self.current_step = ""
            
            if self.failure_reason != FailureReason.NONE:
                return
            self.failure_reason = reason
            
            match reason:
                case FailureReason.CACHE:
                    self.state = PipelineState.CACHED
                    self.progress = 100.0
                    level, msg = "info", "Pipeline cached"
                case FailureReason.USER_CANCELLED:
                    self.state = PipelineState.CANCELLED
                    level, msg = "warning", "Pipeline cancelled"
                case _:
                    self.state = PipelineState.FAILED
                    level, msg = "error", f"Pipeline stopped ({reason.value})"
            
            self.finished_at = monotonic()
            self.progress = 100.0
            self._frozen = True
        
        if step:
            self.log_event(f"Finished {step}", duration=duration, step=step)
        self.log_event(message or msg, level)

    def add_error(self, error: str):
        with self._lock:
            self.errors.append(error)
        self.stop(FailureReason.ERROR, message=error)

    def add_warning(self, warning: str):
        with self._lock:
            self.warnings.append(warning)
        self.warning(warning)

    def store_result(self, result: VideoResult, source: str = "Pipeline"):
        with self._lock:
            self._check_frozen()
            if self.failure_reason != FailureReason.NONE:
                return
            self.final_result = result
        self.info(f"{source} result stored")

    def has_result(self) -> bool:
        with self._lock:
            return self.final_result is not None

    def log_event(self, message: str, level: str = "info", duration: float | None = None, step: str | None = None):
        EventBus.publish("pipeline.event", PipelineEvent(
            analysis_id=self.analysis_id,
            created_at=monotonic(),
            step=step or self.current_step,
            message=message,
            level=level,
            duration=duration
        ))

    def info(self, msg: str): self.log_event(msg, "info")
    def warning(self, msg: str): self.log_event(msg, "warning")
    def error(self, msg: str): self.log_event(msg, "error")
    def debug(self, msg: str): self.log_event(msg, "debug")
    def trace(self, msg: str): self.log_event(msg, "trace")

    @contextmanager
    def step(self, name: str) -> Generator[None, None, None]:
        self.enter_step(name)
        try:
            yield
        finally:
            self.leave_step()

    def enter_step(self, name: str):
        self.ensure_running()
        with self._lock:
            self.current_step = name
            self._step_started_at = monotonic()
            self.state = PipelineState.RUNNING
        self.info(f"Started {name}")

    def leave_step(self):
        with self._lock:
            duration = monotonic() - self._step_started_at
            step = self.current_step
            self.current_step = ""
            if self.progress_strategy:
                self.progress = self.progress_strategy.next()
                self.completed_steps = self.progress_strategy.completed_steps
        if step:
            self.log_event(f"Finished {step}", duration=duration, step=step)

    def cancel(self):
        self.stop(FailureReason.USER_CANCELLED)

    def require_result(self):
        self._require_attr("final_result", "Result required")

    def set_progress(self, progress: float, message: str = "", completed_steps: int | None = None, total_steps: int | None = None):
        with self._lock:
            old_progress = self.progress
            self.progress = max(0.0, min(progress, 100.0))
            self.progress_message = message
            if completed_steps is not None: self.completed_steps = completed_steps
            if total_steps is not None: self.total_steps = total_steps
            should_log = (int(self.progress / 25) > int(old_progress / 25)) or (self.progress == 100.0)
        if message or should_log:
            step_info = f" ({self.completed_steps}/{self.total_steps})" if self.total_steps > 0 else ""
            self.debug(message or f"Progress: {self.progress:.0f}%{step_info}")

    @property
    def estimated_remaining(self) -> float:
        with self._lock:
            if self.completed_steps <= 0 or self.progress <= 0:
                return 0.0
            elapsed = monotonic() - self.started_at
            rate = elapsed / self.completed_steps
            return rate * (self.total_steps - self.completed_steps)

    def _require_attr(self, attr: str, message: str):
        with self._lock:
            value = getattr(self, attr)
        if value is None:
            self.stop(FailureReason.VALIDATION_FAILED)
            raise ValueError(f"{self.current_step}: {message}")

    def set(self, key: ResultKey, value: Any):
        with self._lock:
            self._check_frozen()
            self.results[key] = value

    def get(self, key: ResultKey) -> Any | None:
        with self._lock:
            return self.results.get(key)

    def contains(self, key: ResultKey) -> bool:
        with self._lock:
            return key in self.results

    def remove(self, key: ResultKey):
        with self._lock:
            self._check_frozen()
            self.results.pop(key, None)

    def require(self, key: ResultKey) -> T:
        val = self.get(key)
        if val is None:
            self.stop(FailureReason.VALIDATION_FAILED)
            raise ValueError(f"{self.current_step}: Missing {key.value}")
        return cast(T, val)