from typing import Dict, Any, List
from backend.workers.worker import Worker
from backend.workers.metrics_collector import MetricsCollector
from backend.workers.metrics_registry import MetricsRegistry


class ManagerStatus:
    def __init__(self):
        self.data: Dict[str, Any] = {}

    def to_dict(self) -> Dict[str, Any]:
        return self.data


class StatusBuilder:
    def __init__(self, workers: List[Worker], metrics: MetricsCollector, registry: MetricsRegistry = None):
        self.workers = workers
        self.metrics = metrics
        self.registry = registry
        self.status = ManagerStatus()

    async def build(self) -> ManagerStatus:
        # Worker snapshots
        self.status.data["workers"] = []
        for w in self.workers:
            snapshot = w.get_snapshot()
            self.status.data["workers"].append({
                "id": w.worker_id,
                "version": w.version,
                "health": {
                    "cpu_usage": snapshot.health.cpu.usage,
                    "memory_usage": snapshot.health.memory.usage,
                    "gpu_usage": snapshot.health.gpu.usage,
                    "gpu_temp_c": snapshot.health.gpu.temp_c,
                    "vram_used": snapshot.health.gpu.vram_used,
                    "vram_total": snapshot.health.gpu.vram_total,
                }
            })

        # Aggregate metrics
        collected = await self.metrics.collect()

        # Compute aggregate P95/P99 from registry if available
        p95_latency = 0.0
        p99_latency = 0.0
        if self.registry and self.workers:
            p95_values = []
            p99_values = []
            for w in self.workers:
                wid = str(w.worker_id)
                try:
                    wm = await self.registry.get_worker_metrics(wid)
                    p95_values.append(wm.latency_p95)
                    p99_values.append(wm.latency_p99)
                except Exception:
                    pass
            if p95_values:
                p95_latency = max(p95_values)  # worst-case across workers
            if p99_values:
                p99_latency = max(p99_values)

        # CPU/Memory averages from snapshots
        snapshots = [w.get_snapshot() for w in self.workers]
        cpu_avg = sum(s.health.cpu.usage for s in snapshots) / len(snapshots) if snapshots else 0.0
        ram_avg = sum(s.health.memory.usage for s in snapshots) / len(snapshots) if snapshots else 0.0

        self.status.data["metrics"] = {
            **collected,
            "cpu_avg": cpu_avg,
            "ram_avg": ram_avg,
            "tasks_per_sec": collected.get("throughput", 0),
            "p95_latency": p95_latency,
            "p99_latency": p99_latency,
            "restart_count": 0,
            "failure_count": 0,
            "avg_retry": 0.0
        }
        return self.status