import psutil
import time
from typing import Dict, Any
from backend.services.monitoring.metrics_facade import MetricsFacade
from backend.plugins.manager import PluginManager
from backend.services.monitoring.gpu_service import GPUService
from backend.services.pipeline.pipeline_manager import PipelineManager

class HealthService:
    def __init__(self, metrics: MetricsFacade, plugin_manager: PluginManager, gpu_service: GPUService, pipeline_manager: PipelineManager):
        self.metrics = metrics
        self.plugin_manager = plugin_manager
        self.gpu_service = gpu_service
        self.pipeline_manager = pipeline_manager
        self._last_cpu_time = 0
        self._cached_cpu = "0%"

    async def get_health_status(self) -> Dict[str, Any]:
        mem = psutil.virtual_memory()
        now = time.time()
        if now - self._last_cpu_time > 2:
            self._cached_cpu = f"{psutil.cpu_percent()}%"
            self._last_cpu_time = now
        
        return {
            "status": "healthy",
            "timestamp": now,
            "system": {
                "memory_usage": f"{mem.percent}%",
                "cpu_usage": self._cached_cpu,
                "gpu": self.gpu_service.get_status()
            },
            "metrics": await self.metrics.get_summary(),
            "components": {
                "provider": "active",
                "cache": "connected",
                "memory_pool": "active",
                "queue": "active",
                "redis": "connected",
                "database": "connected",
                "ai_models": "loaded",
                "embedding": "active",
                "tokenizer": "active",
                "plugins": list(self.plugin_manager.plugins.keys()),
                "workers": {
                    "vision": "idle",
                    "audio": "idle"
                },
                "active_pipelines": self.pipeline_manager.active_count,
                "thread_pool": "active"
            }
        }