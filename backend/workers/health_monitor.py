import asyncio
from typing import Dict, Deque
from collections import deque
from backend.workers.health_models import WorkerHealth, CPUHealth, MemoryHealth, GPUHealth

class HealthMonitor:
    def __init__(self, window_size: int = 10):
        self.window_size = window_size
        self.health_history: Dict[int, Deque[WorkerHealth]] = {}
        self.moving_averages: Dict[int, WorkerHealth] = {}

    def update_health(self, worker_id: int, health: WorkerHealth):
        if worker_id not in self.health_history:
            self.health_history[worker_id] = deque(maxlen=self.window_size)
        
        self.health_history[worker_id].append(health)
        self._calculate_moving_average(worker_id)

    def _calculate_moving_average(self, worker_id: int):
        history = self.health_history[worker_id]
        if not history:
            return

        count = len(history)
        
        # CPU
        avg_cpu = sum(h.cpu.usage for h in history) / count
        
        # Memory
        avg_mem = sum(h.memory.usage for h in history) / count
        
        # GPU
        avg_gpu_usage = sum(h.gpu.usage for h in history) / count
        avg_gpu_temp = sum(h.gpu.temp_c for h in history) / count
        avg_vram_used = sum(h.gpu.vram_used for h in history) / count
        avg_vram_total = sum(h.gpu.vram_total for h in history) / count
        avg_fan_speed = sum(h.gpu.fan_speed_rpm for h in history) // count
        avg_mem_free = sum(h.gpu.memory_free_gb for h in history) / count
        
        # System
        avg_disk_io = sum(h.disk_io_percent for h in history) / count
        avg_network_rx = sum(h.network_rx_mb for h in history) / count
        
        self.moving_averages[worker_id] = WorkerHealth(
            cpu=CPUHealth(usage=avg_cpu),
            memory=MemoryHealth(usage=avg_mem),
            gpu=GPUHealth(
                usage=avg_gpu_usage,
                temp_c=avg_gpu_temp,
                vram_used=avg_vram_used,
                vram_total=avg_vram_total,
                fan_speed_rpm=avg_fan_speed,
                memory_free_gb=avg_mem_free
            ),
            disk_io_percent=avg_disk_io,
            network_rx_mb=avg_network_rx
        )

    def get_health(self, worker_id: int) -> WorkerHealth:
        return self.moving_averages.get(worker_id, WorkerHealth())