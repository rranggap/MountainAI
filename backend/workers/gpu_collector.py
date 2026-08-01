import logging
from typing import Dict

logger = logging.getLogger(__name__)

class GPUCollector:
    def __init__(self):
        self.pynvml = None
        try:
            import pynvml
            pynvml.nvmlInit()
            self.pynvml = pynvml
        except Exception as e:
            logger.warning(f"NVML not available: {e}")

    def collect(self) -> Dict[str, float]:
        metrics = {
            "gpu_usage": 0.0,
            "gpu_temp_c": 0.0,
            "vram_used": 0.0,
            "vram_total": 0.0
        }
        
        if self.pynvml:
            try:
                count = self.pynvml.nvmlDeviceGetCount()
                best_gpu = None
                min_usage = 101.0
                
                # Collect metrics for all GPUs to allow scheduler to decide
                # We report the aggregate or primary GPU metrics
                handle = self.pynvml.nvmlDeviceGetHandleByIndex(0)
                util = self.pynvml.nvmlDeviceGetUtilizationRates(handle)
                mem = self.pynvml.nvmlDeviceGetMemoryInfo(handle)
                temp = self.pynvml.nvmlDeviceGetTemperature(handle, self.pynvml.NVML_TEMPERATURE_GPU)
                
                metrics["gpu_usage"] = float(util.gpu)
                metrics["gpu_temp_c"] = float(temp)
                metrics["vram_used"] = float(mem.used / (1024**2))
                metrics["vram_total"] = float(mem.total / (1024**2))
            except Exception as e:
                logger.error(f"Error collecting GPU metrics: {e}")
        
        return metrics
