import logging
import pynvml

logger = logging.getLogger(__name__)

class GPUMonitor:
    _initialized = False

    @classmethod
    def init(cls):
        try:
            pynvml.nvmlInit()
            cls._initialized = True
        except Exception as e:
            logger.warning("NVML init failed: %s", e)

    @classmethod
    def get_stats(cls):
        if not cls._initialized:
            return {"gpu_usage": 0.0, "vram_used": 0.0, "temperature": 0.0}
        
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            
            return {
                "gpu_usage": util.gpu,
                "vram_used": mem.used / (1024**2),
                "temperature": temp
            }
        except Exception:
            return {"gpu_usage": 0.0, "vram_used": 0.0, "temperature": 0.0}