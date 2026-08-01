from dataclasses import dataclass, field

from backend.workers.metrics_registry import WorkerMetrics
from backend.workers.health_models import WorkerHealth
from backend.workers.scheduler_config import SchedulerWeights, SchedulerConfig, DEFAULT_WEIGHTS

@dataclass
class WorkerScore:
    worker_id: str
    base_score: float
    metrics: WorkerMetrics
    health: WorkerHealth
    loaded_models: frozenset
    target_model: str
    config: SchedulerConfig = field(default_factory=SchedulerConfig)
    weights: SchedulerWeights = field(default_factory=lambda: DEFAULT_WEIGHTS)

    def _sigmoid_normalize(self, value: float, midpoint: float, steepness: float = 0.01) -> float:
        """Normalize value using sigmoid function to penalize high values."""
        import math
        return 1.0 / (1.0 + math.exp(steepness * (value - midpoint)))

    def _normalize(self, value: float, min_val: float, max_val: float) -> float:
        """Normalize value to 0-1 range."""
        if max_val == min_val:
            return 0.5
        return max(0.0, min(1.0, (value - min_val) / (max_val - min_val)))

    def calculate(self) -> float:
        """Calculate normalized worker score (0.0 - 1.0)."""
        # 1. Model Affinity (0 or 1)
        affinity = 1.0 if self.target_model in self.loaded_models else 0.0
        
        # 2. Load (Sigmoid scaling: 0 is best, 1 is worst)
        # Midpoint at 50% of max threshold
        norm_latency = 1.0 - self._sigmoid_normalize(self.metrics.execution_latency, self.config.MAX_EXECUTION_LATENCY_MS * 0.5)
        norm_queue = 1.0 - self._sigmoid_normalize(self.metrics.queue_delay, self.config.MAX_QUEUE_DELAY_MS * 0.5)
        load = (norm_latency + norm_queue) / 2.0
        
        # 3. Health (Normalized 0-1, 0 is best)
        norm_cpu = self._normalize(self.health.cpu.usage, 0, self.config.CPU_USAGE_THRESHOLD)
        norm_mem = self._normalize(self.health.memory.usage, 0, self.config.MEMORY_USAGE_THRESHOLD)
        
        # Health weights for AI Inference: VRAM 50%, GPU 25%, Temp 10%, RAM 10%, CPU 5%
        # Normalize raw metrics (0 is best, 1 is worst)
        norm_vram = self._normalize(self.health.gpu.vram_used / max(self.health.gpu.vram_total, 1.0), 0, 1.0)
        norm_gpu = self._normalize(self.health.gpu.usage, 0, 1.0)
        norm_temp = self._normalize(self.health.gpu.temp_c, 0, 90.0) # 90C as max
        
        # Scheduler calculates the health score
        health = (
            (norm_vram * 0.50) +
            (norm_gpu * 0.25) +
            (norm_temp * 0.10) +
            (norm_mem * 0.10) +
            (norm_cpu * 0.05)
        )

        # 4. Performance (Throughput & Success Rate)
        norm_throughput = self._normalize(self.metrics.throughput, 0, max(self.metrics.highest_throughput, 1.0))
        norm_success = self.metrics.success_rate # Already 0-1
        
        # Weighted sum (0-1)
        score = (
            (affinity * self.weights.model_affinity_weight) +
            ((1.0 - load) * self.weights.load_weight) +
            ((1.0 - health) * self.weights.health_weight) +
            (norm_throughput * self.weights.THROUGHPUT_WEIGHT) +
            (norm_success * self.weights.SUCCESS_RATE_WEIGHT) +
            (self.base_score * self.weights.BASE_SCORE_WEIGHT)
        )
        
        total_weight = (
            self.weights.model_affinity_weight + 
            self.weights.load_weight + 
            self.weights.health_weight +
            self.weights.THROUGHPUT_WEIGHT +
            self.weights.SUCCESS_RATE_WEIGHT +
            self.weights.BASE_SCORE_WEIGHT
        )
        return score / max(total_weight, 1.0)
