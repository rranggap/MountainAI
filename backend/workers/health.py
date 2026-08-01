from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import psutil
import os

@dataclass
class WorkerHealth:
    worker_id: int
    cpu_percent: float = 0.0
    ram_percent: float = 0.0
    gpu_percent: float = 0.0
    vram_percent: float = 0.0
    cuda_memory_mb: float = 0.0
    temperature: float = 0.0
    fps: float = 0.0
    queue_latency: float = 0.0
    last_heartbeat: datetime = field(default_factory=datetime.utcnow)

    _process_cache = {}

    @classmethod
    def collect(cls, worker_id: int, pid: Optional[int] = None) -> "WorkerHealth":
        target_pid = pid or os.getpid()
        try:
            if target_pid not in cls._process_cache:
                cls._process_cache[target_pid] = psutil.Process(target_pid)
                cls._process_cache[target_pid].cpu_percent() # First call returns 0.0
            
            process = cls._process_cache[target_pid]
            cpu = process.cpu_percent(interval=None)
            ram = process.memory_percent()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            cpu, ram = 0.0, 0.0
            
        return cls(
            worker_id=worker_id,
            cpu_percent=cpu,
            ram_percent=ram,
            gpu_percent=0.0,
            vram_percent=0.0,
            cuda_memory_mb=0.0,
            temperature=0.0,
            fps=0.0,
            queue_latency=0.0,
            last_heartbeat=datetime.utcnow()
        )
