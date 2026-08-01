import asyncio
import logging
from typing import Any, Callable, Dict, List

logger = logging.getLogger(__name__)

class EventBus:
    def __init__(self):
        self._subscribers: Dict[type, List[Callable]] = {}
        self._queue = asyncio.Queue()
        self._running = True
        self._task = asyncio.create_task(self._process_events())

    async def publish(self, event: Any):
        await self._queue.put(event)

    def subscribe(self, event_type: type, callback: Callable):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    async def _process_events(self):
        while self._running:
            event = await self._queue.get()
            try:
                event_type = type(event)
                if event_type in self._subscribers:
                    for callback in self._subscribers[event_type]:
                        # Fire and forget: create task without awaiting
                        asyncio.create_task(self._safe_callback(callback, event))
            except Exception as e:
                logger.error(f"Error dispatching event {type(event)}: {e}")
            finally:
                self._queue.task_done()

    async def _safe_callback(self, callback, event):
        try:
            await callback(event)
        except Exception as e:
            logger.error(f"Error in subscriber callback: {e}")

    def stop(self):
        self._running = False
        self._task.cancel()