"""
Per-worker metrics history with percentile, rolling average, and trend analysis.

Stores raw samples in bounded deques so the scheduler can compute
P95/P99 latency, rolling averages, and detect performance trends.
"""

import math
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, List, Optional


@dataclass(frozen=True)
class PercentileSnapshot:
    """Immutable snapshot of computed percentiles and statistics."""
    p50: float = 0.0
    p95: float = 0.0
    p99: float = 0.0
    mean: float = 0.0
    min_val: float = 0.0
    max_val: float = 0.0
    count: int = 0
    trend: float = 0.0  # positive = getting worse, negative = improving


class TimeSeriesBuffer:
    """Fixed-size deque with percentile and trend computation."""

    __slots__ = ("_data", "_maxlen")

    def __init__(self, maxlen: int = 100):
        self._maxlen = maxlen
        self._data: Deque[float] = deque(maxlen=maxlen)

    def record(self, value: float):
        self._data.append(value)

    @property
    def values(self) -> List[float]:
        return list(self._data)

    @property
    def count(self) -> int:
        return len(self._data)

    def percentile(self, p: float) -> float:
        """Calculate the p-th percentile (0-100) using linear interpolation."""
        if not self._data:
            return 0.0
        sorted_data = sorted(self._data)
        n = len(sorted_data)
        if n == 1:
            return sorted_data[0]
        # Percentile index (0-based)
        k = (p / 100.0) * (n - 1)
        lower = int(math.floor(k))
        upper = min(lower + 1, n - 1)
        frac = k - lower
        return sorted_data[lower] * (1 - frac) + sorted_data[upper] * frac

    def mean(self) -> float:
        if not self._data:
            return 0.0
        return sum(self._data) / len(self._data)

    def trend(self, recent_fraction: float = 0.3) -> float:
        """Compare recent window mean vs overall mean.

        Returns:
            > 0 means getting worse (recent values higher than overall)
            < 0 means improving (recent values lower than overall)
            0 means stable or insufficient data
        """
        n = len(self._data)
        if n < 4:
            return 0.0
        recent_size = max(2, int(n * recent_fraction))
        recent = list(self._data)[-recent_size:]
        overall_mean = sum(self._data) / n
        recent_mean = sum(recent) / len(recent)
        if overall_mean == 0:
            return 0.0
        # Normalized difference: +1 means recent is 2x overall, -0.5 means recent is half
        return (recent_mean - overall_mean) / overall_mean

    def snapshot(self) -> PercentileSnapshot:
        """Create an immutable snapshot of current statistics."""
        if not self._data:
            return PercentileSnapshot()
        return PercentileSnapshot(
            p50=self.percentile(50),
            p95=self.percentile(95),
            p99=self.percentile(99),
            mean=self.mean(),
            min_val=min(self._data),
            max_val=max(self._data),
            count=len(self._data),
            trend=self.trend()
        )

    def clear(self):
        self._data.clear()


class WorkerMetricsHistory:
    """Per-worker history for latency, throughput, and queue delay.

    Usage:
        history = WorkerMetricsHistory(maxlen=100)
        history.latency.record(42.5)
        history.throughput.record(3.2)
        history.queue_delay.record(10.0)

        snap = history.latency.snapshot()
        print(snap.p95, snap.p99, snap.trend)
    """

    __slots__ = ("latency", "throughput", "queue_delay", "dispatch_latency", "heartbeat_latency")

    def __init__(self, maxlen: int = 100):
        self.latency = TimeSeriesBuffer(maxlen)          # execution latency (ms)
        self.throughput = TimeSeriesBuffer(maxlen)        # tasks/sec samples
        self.queue_delay = TimeSeriesBuffer(maxlen)       # queue wait time (ms)
        self.dispatch_latency = TimeSeriesBuffer(maxlen)  # dispatch overhead (ms)
        self.heartbeat_latency = TimeSeriesBuffer(maxlen) # heartbeat round-trip (ms)