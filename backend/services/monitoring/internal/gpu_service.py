import logging
import pynvml
import time
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class GPUService:
    def __init__(self):
        self._initialized = False
        self._cache: Dict[str, Any] = {}
        self._last_update = 0.0
        self._ttl = 5.0
        self._initialize()

    def _initialize(self):
        try:
            pynvml.nvmlInit()
            self._initialized = True
        except Exception as e:
            logger.warning("NVML init failed: %s", e)

    def shutdown(self):
        if self._initialized:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass

    def get_status(self) -> Dict[str, Any]:
        if not self._initialized:
            return {"status": "unavailable"}
        
        if time.time() - self._last_update < self._ttl:
            return self._cache
        
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            
            self._cache = {
                "status": "ok",
                "driver": pynvml.nvmlSystemGetDriverVersion(),
                "memory_used": mem.used,
                "memory_total": mem.total,
                "gpu_util": util.gpu
            }
            self._last_update = time.time()
        except Exception as e:
            logger.error("Failed to get GPU status: %s", e)
            return {"status": "error", "message": str(e)}
            
        return self._cache
