from abc import ABC, abstractmethod
from typing import Dict, Any

class ScalingPolicy(ABC):
    @abstractmethod
    def calculate_target(self, metrics: Dict[str, Any]) -> int:
        pass

class CPUScalingPolicy(ScalingPolicy):
    def __init__(self, target_cpu=70, min_workers=1, max_workers=10):
        self.target_cpu = target_cpu
        self.min_workers = min_workers
        self.max_workers = max_workers

    def calculate_target(self, metrics: Dict[str, Any]) -> int:
        cpu = metrics.get("cpu_percent", 0)
        if cpu > self.target_cpu:
            return min(self.max_workers, self.min_workers + 1)
        elif cpu < self.target_cpu / 2:
            return max(self.min_workers, self.min_workers - 1)
        return self.min_workers

class QueueScalingPolicy(ScalingPolicy):
    def __init__(self, target_queue=50, min_workers=1, max_workers=10):
        self.target_queue = target_queue
        self.min_workers = min_workers
        self.max_workers = max_workers

    def calculate_target(self, metrics: Dict[str, Any]) -> int:
        waiting = metrics.get("queue_waiting", 0)
        if waiting > self.target_queue:
            return min(self.max_workers, self.min_workers + 2)
        return self.min_workers