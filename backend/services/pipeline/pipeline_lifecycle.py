import logging
from backend.services.pipeline.internal.pipeline_context import PipelineContext, PipelineStatus

logger = logging.getLogger(__name__)

class PipelineLifecycle:
    def __init__(self, metrics_service, pipeline_manager):
        self.metrics_service = metrics_service
        self.pipeline_manager = pipeline_manager

    async def start(self, context: PipelineContext):
        self.pipeline_manager.register_pipeline(context.analysis_id)
        logger.info("[%s] Starting analysis pipeline for %s", context.analysis_id, context.video_path.name)
        if context.config.enable_metrics:
            await self.metrics_service.start_analysis(context.analysis_id, context.video_path.name)

    async def success(self, context: PipelineContext):
        await self._finish(context, PipelineStatus.COMPLETED)

    async def failed(self, context: PipelineContext, error: str):
        await self._finish(context, PipelineStatus.FAILED, error)

    async def cancelled(self, context: PipelineContext):
        await self._finish(context, PipelineStatus.CANCELLED)

    async def _finish(self, context: PipelineContext, status: PipelineStatus, error: str = None):
        self.pipeline_manager.unregister_pipeline(context.analysis_id)
        context.close()
        if context.config.enable_metrics:
            await self.metrics_service.finish_analysis(
                context.analysis_id,
                status=status.value,
                error=error
            )
        logger.info("[%s] Analysis pipeline finished with status %s in %.2fs", context.analysis_id, status.value, context.duration)
