import logging
import time
import asyncio
from typing import Dict, Any, List, Optional, TYPE_CHECKING
from dataclasses import dataclass, replace, field
from contextlib import asynccontextmanager

from backend.workers.metrics_history import WorkerMetricsHistory, PercentileSnapshot

logger = logging.getLogger(__name__)


@dataclass
class WorkerMetrics:
    # EMA values (for backward compatibility + fast access)
    dispatch_latency: float = 0.0
    heartbeat_latency: float = 0.0
    execution_latency: float = 0.0
    throughput: float = 0.0
    highest_throughput: float = 0.0
    success_rate: float = 1.0
    queue_delay: float = 0.0
    cpu: float = 0.0
    gpu: float = 0.0
    memory: float = 0.0

    # Percentile snapshots (computed from history)
    latency_p95: float = 0.0
    latency_p99: float = 0.0
    latency_trend: float = 0.0          # >0 degrading, <0 improving
    queue_delay_p95: float = 0.0
    queue_delay_p99: float = 0.0
    throughput_mean: float = 0.0
    throughput_trend: float = 0.0

    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)


@dataclass
class WorkerRuntimeState:
    metrics: WorkerMetrics
    history: WorkerMetricsHistory = field(default_factory=lambda: WorkerMetricsHistory(maxlen=100))
    counts: Dict[str, int] = None

    def __post_init__(self):
        if self.counts is None:
            self.counts = {"total": 0, "failed": 0}


class MetricsRegistry:
    def __init__(self, namespace: str = "default", window_size: int = 60, history_maxlen: int = 100):
        self.namespace = namespace
        self._workers: Dict[str, WorkerRuntimeState] = {}
        self._window_size = window_size
        self._history_maxlen = history_maxlen
        self._alpha = 0.1
        self._global_lock = asyncio.Lock()
        self._worker_locks: Dict[str, asyncio.Lock] = {}

    async def _get_worker_lock(self, worker_id: str) -> asyncio.Lock:
        async with self._global_lock:
            if worker_id not in self._worker_locks:
                self._worker_locks[worker_id] = asyncio.Lock()
            return self._worker_locks[worker_id]

    def _get_or_init_worker(self, worker_id: str) -> WorkerRuntimeState:
        if worker_id not in self._workers:
            self._workers[worker_id] = WorkerRuntimeState(
                metrics=WorkerMetrics(),
                history=WorkerMetricsHistory(maxlen=self._history_maxlen)
            )
        return self._workers[worker_id]

    def _sync_percentiles(self, state: WorkerRuntimeState):
        """Recompute percentile fields from history buffers into WorkerMetrics."""
        w = state.metrics
        h = state.history

        lat_snap = h.latency.snapshot()
        w.latency_p95 = lat_snap.p95
        w.latency_p99 = lat_snap.p99
        w.latency_trend = lat_snap.trend

        qd_snap = h.queue_delay.snapshot()
        w.queue_delay_p95 = qd_snap.p95
        w.queue_delay_p99 = qd_snap.p99

        tp_snap = h.throughput.snapshot()
        w.throughput_mean = tp_snap.mean
        w.throughput_trend = tp_snap.trend

    async def record_execution_time(self, worker_id: str, duration: float, metric_type: str = "execution"):
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            w = state.metrics
            h = state.history

            field_map = {
                "dispatch": "dispatch_latency",
                "heartbeat": "heartbeat_latency",
                "execution": "execution_latency"
            }
            history_map = {
                "dispatch": h.dispatch_latency,
                "heartbeat": h.heartbeat_latency,
                "execution": h.latency
            }

            field_name = field_map.get(metric_type, "execution_latency")
            current_val = getattr(w, field_name)

            # EMA update
            w.update(**{field_name: (1 - self._alpha) * current_val + self._alpha * duration})

            # History update
            buffer = history_map.get(metric_type, h.latency)
            buffer.record(duration)

            self._sync_percentiles(state)

    async def record_completed_task(self, worker_id: str, execution_time_ms: float = 1000.0):
        """Record task completion and update throughput based on actual execution efficiency."""
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            tasks_per_sec = 1000.0 / max(execution_time_ms, 1.0)
            w = state.metrics
            new_throughput = (w.throughput * (1.0 - self._alpha)) + (tasks_per_sec * self._alpha)
            new_highest = max(w.highest_throughput, new_throughput)
            w.update(throughput=new_throughput, highest_throughput=new_highest)

            # History update
            state.history.throughput.record(tasks_per_sec)
            self._sync_percentiles(state)

    async def record_queue_delay(self, worker_id: str, delay_ms: float):
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            w = state.metrics
            w.update(queue_delay=(1 - self._alpha) * w.queue_delay + self._alpha * delay_ms)

            # History update
            state.history.queue_delay.record(delay_ms)
            self._sync_percentiles(state)

    async def record_task_result(self, worker_id: str, success: bool):
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            state.counts["total"] += 1
            if not success:
                state.counts["failed"] += 1

            w = state.metrics
            success_rate = (state.counts["total"] - state.counts["failed"]) / state.counts["total"]
            w.update(success_rate=success_rate)

    async def record_worker_telemetry(self, worker_id: str, cpu: float, gpu: float, memory: float):
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            state.metrics.update(cpu=cpu, gpu=gpu, memory=memory)

    async def get_worker_metrics(self, worker_id: str) -> WorkerMetrics:
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            self._sync_percentiles(state)
            return replace(state.metrics)

    async def get_latency_snapshot(self, worker_id: str) -> PercentileSnapshot:
        """Get detailed latency percentile snapshot for a worker."""
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            return state.history.latency.snapshot()

    async def get_queue_delay_snapshot(self, worker_id: str) -> PercentileSnapshot:
        """Get detailed queue delay percentile snapshot for a worker."""
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            return state.history.queue_delay.snapshot()

    async def get_throughput_snapshot(self, worker_id: str) -> PercentileSnapshot:
        """Get detailed throughput percentile snapshot for a worker."""
        async with await self._get_worker_lock(worker_id):
            state = self._get_or_init_worker(worker_id)
            return state.history.throughput.snapshot()

    async def remove_worker(self, worker_id: str):
        """Remove worker metrics from registry when worker expires."""
        async with self._global_lock:
            if worker_id in self._workers:
                del self._workers[worker_id]
            if worker_id in self._worker_locks:
                del self._worker_locks[worker_id]
        logger.info(f"Metrics for worker {worker_id} removed.")

    @asynccontextmanager
    async def timer(self, worker_id: str, metric_type: str = "execution"):
        start = time.perf_counter()
        try:
            yield
        finally:
            duration_ms = (time.perf_counter() - start) * 1000
            await self.record_execution_time(str(worker_id), duration_ms, metric_type=metric_type)