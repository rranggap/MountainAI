from dataclasses import dataclass

@dataclass
class QueueMetrics:
    waiting: int = 0
    throughput: float = 0.0
    completed: int = 0
    failed: int = 0
    by_type: dict = None

    def __post_init__(self):
        if self.by_type is None:
            self.by_type = {}
