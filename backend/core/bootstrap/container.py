from backend.core.bootstrap.ai_container import AIContainer
from backend.core.bootstrap.repository_container import RepositoryContainer
from backend.core.bootstrap.pipeline_container import PipelineContainer
from backend.core.bootstrap.business_container import BusinessContainer

class ServiceContainer:
    """
    Root dependency injection container.
    """

    ai: AIContainer
    repo: RepositoryContainer
    business: BusinessContainer
    pipeline: PipelineContainer

    def __init__(self) -> None:
        self.ai = AIContainer()
        self.repo = RepositoryContainer()
        self.business = BusinessContainer()
        self.pipeline = PipelineContainer(self)

    def shutdown(self) -> None:
        """Release all resources."""
        self.pipeline.shutdown()
        self.ai.shutdown()

