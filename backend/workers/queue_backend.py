from abc import ABC, abstractmethod
from typing import Optional
from backend.workers.task import Task

class QueueBackend(ABC):
    @abstractmethod
    async def enqueue(self, task: Task): pass
    
    @abstractmethod
    async def dequeue(self) -> Optional[Task]: pass
    
    @abstractmethod
    async def ack(self, task: Task): pass
    
    @abstractmethod
    async def fail(self, task: Task): pass

    @abstractmethod
    async def retry(self, task: Task): pass

    @abstractmethod
    async def cancel(self, task_id: str): pass

    @abstractmethod
    async def heartbeat(self, task_id: str): pass

    @abstractmethod
    async def get_stats(self) -> dict: pass

    @abstractmethod
    async def shutdown(self): pass
