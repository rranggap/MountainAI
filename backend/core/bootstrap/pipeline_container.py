from backend.services.pipeline.analysis_pipeline import AnalysisPipeline
from backend.services.pipeline.internal.pipeline_step import TimedPipelineStep
from backend.services.pipeline.pipeline_registry import pipeline_registry
from backend.services.pipeline.runner import PipelineRunner
from backend.services.monitoring.metrics_facade import MetricsFacade
from backend.services.monitoring.internal.tracing_service import TracingService
from backend.services.analysis.video_analysis_service import VideoAnalysisService
from backend.core.lifecycle.settings import settings
from backend.core.di.async_resolver import DependencyResolver

class PipelineContainer:
    def __init__(self, container):
        self.container = container
        self.resolver = DependencyResolver(container)
        self._metrics = None
        self._pipeline = None
        self._analysis_service = None

    @property
    def metrics(self):
        if self._metrics is None:
            self._metrics = self.resolver.resolve(MetricsFacade)
        return self._metrics

    def _get_step_instance(self, step_name):
        step_class = pipeline_registry.get(step_name)
        return self.resolver.resolve(step_class)

    @property
    def pipeline(self):
        if self._pipeline is None:
            steps = [
                TimedPipelineStep(self._get_step_instance(name), self.metrics)
                for name in settings.PIPELINE_CONFIG
            ]
            self._pipeline = AnalysisPipeline(
                steps=steps, 
                metrics_service=self.metrics,
                runner=self.resolver.resolve(PipelineRunner),
                tracing=self.resolver.resolve(TracingService)
            )
        return self._pipeline

    @property
    def analysis_service(self):
        if self._analysis_service is None:
            self._analysis_service = VideoAnalysisService(pipeline=self.pipeline)
        return self._analysis_service

    def shutdown(self):
        if self._metrics:
            self._metrics.stop()
