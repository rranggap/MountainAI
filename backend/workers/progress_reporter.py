from typing import Protocol, Optional

class ProgressReporter(Protocol):
    async def report(self, task_id: str, progress: float, status: Optional[str] = None):
        ...

class DefaultProgressReporter:
    async def report(self, task_id: str, progress: float, status: Optional[str] = None):
        # Implementasi default logging atau update ke DB
        pass