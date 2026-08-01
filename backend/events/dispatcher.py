import asyncio
import logging
import time
from typing import List
from backend.events.event import Event
from backend.events.event_handler import EventHandler
from backend.events.publish_result import PublishResult

logger = logging.getLogger(__name__)

class EventDispatcher:
    def __init__(self, max_concurrency: int = 50):
        self._semaphore = asyncio.Semaphore(max_concurrency)

    async def _run_handler(self, handler: EventHandler, event: Event):
        async with self._semaphore:
            try:
                return await handler.handle(event)
            except Exception as e:
                logger.exception(
                    "Event %s failed in handler %s",
                    type(event).__name__,
                    handler.__class__.__name__,
                )
                raise e

    async def dispatch(self, event: Event, handlers: List[EventHandler]) -> PublishResult:
        if not handlers:
            return PublishResult(skipped=1)

        start_time = time.perf_counter()
        tasks = [self._run_handler(handler, event) for handler in handlers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        duration_ms = (time.perf_counter() - start_time) * 1000
        
        handled = 0
        failed = 0
        for res in results:
            if isinstance(res, Exception):
                failed += 1
            else:
                handled += 1
        
        return PublishResult(handled=handled, failed=failed, duration_ms=round(duration_ms, 2))
