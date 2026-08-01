import logging
from backend.workers.exceptions import RetryableError

logger = logging.getLogger(__name__)

class WorkerRetry:
    def __init__(self, retry_policy):
        self.policy = retry_policy

    async def handle_failure(self, task, exception, queue):
        if isinstance(exception, self.policy.retryable_exceptions) and task.execution.retry_count < self.policy.max_retries:
            task.execution.retry_count += 1
            logger.info("Retrying task %s (attempt %d)", task.id, task.execution.retry_count)
            await queue.retry(task)
        else:
            logger.error("Task %s failed permanently", task.id)
            await queue.fail(task)
