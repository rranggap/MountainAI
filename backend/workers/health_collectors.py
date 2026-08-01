from abc import ABC, abstractmethod
import psutil
import shutil

class HealthCollector(ABC):
    @abstractmethod
    def collect(self) -> dict:
        pass

class CPUCollector(HealthCollector):
    def collect(self) -> dict:
        return {"cpu_usage": psutil.cpu_percent()}

class MemoryCollector(HealthCollector):
    def collect(self) -> dict:
        return {"memory_usage": psutil.virtual_memory().percent}

class GPUCollector(HealthCollector):
    def collect(self) -> dict:
        # Placeholder: Implement with pynvml for real metrics
        return {"gpu_usage": 0.0, "vram_used": 0.0, "vram_total": 0.0}

class DiskCollector(HealthCollector):
    def collect(self) -> dict:
        return {"disk_io_percent": psutil.disk_io_counters().read_bytes / 1024 / 1024 if psutil.disk_io_counters() else 0.0}

class NetworkCollector(HealthCollector):
    def collect(self) -> dict:
        net = psutil.net_io_counters()
        return {"network_rx_mb": net.bytes_recv / 1024 / 1024, "network_tx_mb": net.bytes_sent / 1024 / 1024}