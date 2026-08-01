from typing import Protocol, Any, Callable, Awaitable
from dataclasses import dataclass
import logging
import asyncio
from backend.services.pipeline.internal.pipeline_context import PipelineCancelled
from backend.logging_config import correlation_id_var

logger = logging.getLogger(__name__)

class PipelineStep(Protocol):
    async def execute(self, context: Any) -> Any: ...

class Middleware(Protocol):
    async def __call__(self, step: PipelineStep, context: Any, next_middleware: Callable[[], Awaitable[Any]]) -> Any: ...

class LoggingMiddleware:
    async def __call__(self, step: PipelineStep, context: Any, next_middleware: Callable[[], Awaitable[Any]]) -> Any:
        step_name = step.step_name

        # Ambil analysis_id dan setel sebagai correlation_id untuk proses ini
        analysis_id = getattr(context, "analysis_id", "NO-ID")
        token = correlation_id_var.set(analysis_id)

        logger.info("Executing step: %s", step_name)
        try:
            return await next_middleware()
        finally:
            logger.info("Finished step: %s", step_name)
            # Reset variabel konteks setelah selesai
            correlation_id_var.reset(token)

class RetryMiddleware:
    def __init__(self, retries: int = 3, retryable_exceptions: tuple = (TimeoutError, ConnectionError)):
        self.retries = retries
        self.retryable_exceptions = retryable_exceptions

    async def __call__(self, step: PipelineStep, context: Any, next_middleware: Callable[[], Awaitable[Any]]) -> Any:
        for i in range(self.retries):
            try:
                return await next_middleware()
            except (PipelineCancelled, asyncio.CancelledError, KeyboardInterrupt) as e:
                raise e
            except self.retryable_exceptions as e:
                if i == self.retries - 1: raise e
                # exc_info=True untuk merekam Stack Trace lengkap ke file log
                logger.warning("Retry %d/%d for %s", i + 1, self.retries, step.__class__.__name__, exc_info=True)
            except Exception as e:
                # Rekam error tak terduga dengan Stack Trace sebelum di-raise
                logger.error("Unexpected error in %s", step.__class__.__name__, exc_info=True)
                raise e

class MetricsMiddleware:
    def __init__(self, metrics_service: Any):
        self.metrics_service = metrics_service

    async def __call__(self, step: PipelineStep, context: Any, next_middleware: Callable[[], Awaitable[Any]]) -> Any:
        step_name = step.step_name
        analysis_id = getattr(context, "analysis_id", "unknown")
        
        with self.metrics_service.track_step(analysis_id, step_name):
            try:
                return await next_middleware()
            except Exception as e:
                self.metrics_service.record_failure(analysis_id, step_name, str(e))
                raise