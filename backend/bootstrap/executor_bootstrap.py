from backend.workers.executor_factory import ExecutorFactory
from backend.workers.pipeline_executor import PipelineExecutor
from backend.workers.ai_executor import AIExecutor

def bootstrap_executors(model_service, pipeline, event_bus):
    ExecutorFactory.register(
        "video_analysis",
        PipelineExecutor(pipeline, event_bus)
    )
    ExecutorFactory.register(
        "ocr",
        AIExecutor(model_service, event_bus)
    )
    ExecutorFactory.register(
        "yolo",
        AIExecutor(model_service, event_bus)
    )
    ExecutorFactory.register(
        "audio",
        AIExecutor(model_service, event_bus)
    )
    ExecutorFactory.register(
        "export",
        PipelineExecutor(pipeline, event_bus)
    )