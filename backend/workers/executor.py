import logging
from abc import ABC, abstractmethod
from backend.workers.task import Task

logger = logging.getLogger(__name__)

class TaskExecutor(ABC):
    @abstractmethod
    async def execute(self, task: Task):
        pass

from backend.workers.executor_factory import ExecutorFactory
from backend.workers.circuit_breaker import CircuitBreaker
from backend.workers.rate_limiter import RateLimiter
from backend.workers.exceptions import FatalError

class DefaultTaskExecutor(TaskExecutor):
    _breaker = CircuitBreaker()
    _limiter = RateLimiter(rpm=60)

    async def execute(self, task: Task):
        executor_type = task.executor_type
        if self._breaker.is_paused(executor_type):
            raise FatalError(f"Circuit breaker open for {executor_type}")
            
        await self._limiter.wait(executor_type)
            
        try:
            executor = ExecutorFactory.get_executor(executor_type)
            await executor.execute(task)
            self._breaker.record_success(executor_type)
        except Exception:
            self._breaker.record_failure(executor_type)
            raise