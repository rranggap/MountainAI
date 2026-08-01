import logging
from typing import List, Dict, Any
from backend.workers.queue import TaskQueue

logger = logging.getLogger(__name__)

class DAGScheduler:
    def __init__(self, queue: TaskQueue):
        self.queue = queue

    async def process_pipeline(self, pipeline_id: str, tasks: List[Dict[str, Any]]):
        """
        tasks: List of task definitions with 'id', 'type', 'deps' (list of task ids)
        """
        # 1. Register all tasks in pipeline
        for task in tasks:
            await self.queue.backend.create_task(
                task_id=task['id'],
                task_type=task['type'],
                metadata={"pipeline_id": pipeline_id, "dependencies": task.get('deps', [])}
            )
        
        logger.info(f"Pipeline {pipeline_id} initialized with {len(tasks)} nodes.")

    async def handle_task_completion(self, task_id: str):
        """Triggered when a task completes, check downstream nodes."""
        # Find tasks that depend on this task_id
        downstream_tasks = await self.queue.backend.get_tasks_depending_on(task_id)
        
        for task in downstream_tasks:
            if await self.queue.are_dependencies_met(task.metadata.dependencies):
                await self.queue.update_task_status(task.id, "PENDING")
                logger.info(f"Task {task.id} unblocked by {task_id}")