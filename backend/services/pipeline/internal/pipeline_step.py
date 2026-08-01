from typing import Protocol, runtime_checkable
from backend.services.pipeline.internal.pipeline_context import PipelineContext

@runtime_checkable
class PipelineStep(Protocol):
    """
    Every implementation must:

    - never return None
    - always return PipelineContext
    - may mutate context
    - may raise Exception
    """
    @property
    def step_name(self) -> str:
        ...

    async def execute(self, context: PipelineContext) -> PipelineContext:
        ...
