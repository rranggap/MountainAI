from typing import Protocol, TypeVar, Generic, Any
from backend.events.event import Event

E = TypeVar("E", bound=Event)

class EventHandler(Protocol, Generic[E]):
    async def handle(self, event: E) -> Any:
        ...

import inspect

class SyncEventHandlerAdapter(Generic[E]):
    def __init__(self, handler: Any):
        self.handler = handler

    async def handle(self, event: E) -> Any:
        result = self.handler.handle(event)
        if inspect.isawaitable(result):
            return await result
        return result
