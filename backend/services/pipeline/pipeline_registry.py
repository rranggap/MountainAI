from typing import Dict, Type
from backend.services.pipeline.internal.pipeline_step import PipelineStep

class PipelineRegistry:
    def __init__(self):
        self._steps: Dict[str, Type[PipelineStep]] = {}

    def register(self, name: str, step_cls: Type[PipelineStep]):
        self._steps[name] = step_cls

    def unregister(self, name: str):
        if name in self._steps:
            del self._steps[name]

    def get(self, name: str) -> Type[PipelineStep]:
        if name not in self._steps:
            raise ValueError(f"Invalid pipeline step: {name}")
        return self._steps[name]

    def list(self) -> list[str]:
        return list(self._steps.keys())

# Global instance
pipeline_registry = PipelineRegistry()