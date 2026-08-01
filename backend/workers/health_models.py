from dataclasses import dataclass

@dataclass(frozen=True)
class CPUHealth:
    usage: float = 0.0

@dataclass(frozen=True)
class MemoryHealth:
    usage: float = 0.0

@dataclass(frozen=True)
class GPUHealth:
    usage: float = 0.0
    vram_used: float = 0.0
    vram_total: float = 0.0
    temp_c: float = 0.0
    fan_speed_rpm: int = 0
    memory_free_gb: float = 0.0

@dataclass(frozen=True)
class WorkerHealth:
    cpu: CPUHealth = CPUHealth()
    memory: MemoryHealth = MemoryHealth()
    gpu: GPUHealth = GPUHealth()
    disk_io_percent: float = 0.0
    network_rx_mb: float = 0.0