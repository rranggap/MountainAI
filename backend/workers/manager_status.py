from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass(slots=True)
class ManagerStatus:
    # Worker metrics
    worker_count: int
    idle_workers: int
    running_workers: int
    worker_health: Dict[str, str]  # worker_id: status
    uptime_seconds: float
    
    # Queue metrics
    waiting: int
    running: int
    completed: int
    failed: int
    retry: int
    dlq: int
    queue_depth: int
    completed_last_hour: int
    oldest_waiting_task: Optional[str] = None
    
    # Performance metrics
    throughput: float
    avg_duration: float
    success_rate: float
    queue_latency: float
    avg_retry: float
    
    # Resource metrics
    gpu_usage: Dict[str, float] = field(default_factory=dict)
    worker_cpu: Dict[str, float] = field(default_factory=dict)
    worker_ram: Dict[str, float] = field(default_factory=dict)
    worker_fps: Dict[str, float] = field(default_factory=dict)
    
    # History
    retry_history: List[Dict] = field(default_factory=list)
    active_tasks: List[str] = field(default_factory=list)
