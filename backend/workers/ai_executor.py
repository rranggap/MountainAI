import logging
from backend.workers.executor import TaskExecutor
from backend.workers.task import Task

logger = logging.getLogger(__name__)

class AIExecutor(TaskExecutor):
    def __init__(self, model_service, event_bus):
        self.model_service = model_service
        self.event_bus = event_bus

    async def execute(self, task: Task):
        from backend.events.events import TaskCompletedEvent
        
        logger.info("AIExecutor processing %s", task.id)
        result = await self.model_service.infer(task)
        
        await self.event_bus.publish(TaskCompletedEvent(task=task, result=result))
        return result
