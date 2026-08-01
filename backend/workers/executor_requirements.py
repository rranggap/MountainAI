from dataclasses import dataclass

@dataclass
class ExecutorRequirements:
    gpu_required: bool = False
    min_vram_mb: int = 0
    min_ram_mb: int = 512
    cpu_cores: int = 1