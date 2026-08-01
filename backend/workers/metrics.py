import time
from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class WorkerMetrics:
    idle_time: float = 0.0
    executor_utilization: float = 0.0
    queue_wait_time: float = 0.0
    retry_histogram: Dict[int, int] = field(default_factory=dict)
    avg_gpu_utilization: float = 0.0
    task_timeout_ratio: float = 0.0
    executor_latency: List[float] = field(default_factory=list)
    throughput_per_executor: Dict[str, int] = field(default_factory=dict)
    
    # AI Specific Metrics
    fps_metrics: Dict[str, float] = field(default_factory=dict)
    inference_time: Dict[str, float] = field(default_factory=dict)
    model_load_time: Dict[str, float] = field(default_factory=dict)
    token_usage: int = 0
    queue_depth: Dict[str, int] = field(default_factory=dict)

    def record_latency(self, executor_name: str, duration: float):
        self.executor_latency.append(duration)
        self.throughput_per_executor[executor_name] = self.throughput_per_executor.get(executor_name, 0) + 1

    def record_retry(self, count: int):
        self.retry_histogram[count] = self.retry_histogram.get(count, 0) + 1

    def record_ai_metrics(self, model: str, fps: float, inference: float, load: float):
        self.fps_metrics[model] = fps
        self.inference_time[model] = inference
        self.model_load_time[model] = load
