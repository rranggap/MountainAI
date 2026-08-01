from typing import Sequence, Any, Callable, Awaitable, Dict
from backend.services.pipeline.internal.middleware import Middleware
from backend.services.pipeline.internal.pipeline_step import PipelineStep

class PipelineRunner:
    def __init__(self, middlewares: Sequence[Middleware]):
        self.middlewares = middlewares
        self._cached_chains: Dict[type, Callable] = {}

    async def run_step(self, step: PipelineStep, context: Any) -> Any:
        step_type = type(step)
        
        if step_type not in self._cached_chains:
            self._cached_chains[step_type] = self._compile(step_type)
        
        return await self._cached_chains[step_type](step, context)

    def _compile(self, step_type: type) -> Callable[[PipelineStep, Any], Awaitable[Any]]:
        async def execute_step(step: PipelineStep, context: Any):
            return await step.execute(context)

        chain = execute_step
        for middleware in reversed(self.middlewares):
            chain = self._wrap(middleware, chain)
        return chain

    def _wrap(self, middleware: Middleware, next_middleware: Callable[[PipelineStep, Any], Awaitable[Any]]) -> Callable[[PipelineStep, Any], Awaitable[Any]]:
        async def wrapped(step: PipelineStep, context: Any):
            async def next_step():
                return await next_middleware(step, context)
            return await middleware(step, context, next_step)
        return wrapped
