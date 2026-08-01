import asyncio
import heapq
import time
from typing import Callable, Any

class RetryScheduler:
    def __init__(self):
        self._queue = []  # Min-heap of (retry_at, task_id, callback, args)
        self._condition = asyncio.Condition()
        self._running = True

    async def schedule(self, delay: float, callback: Callable, *args):
        retry_at = time.time() + delay
        async with self._condition:
            heapq.heappush(self._queue, (retry_at, id(callback), callback, args))
            self._condition.notify()

    async def run(self):
        while self._running:
            async with self._condition:
                if not self._queue:
                    await self._condition.wait()
                else:
                    now = time.time()
                    retry_at, _, callback, args = self._queue[0]
                    
                    if now >= retry_at:
                        heapq.heappop(self._queue)
                        asyncio.create_task(callback(*args))
                    else:
                        await asyncio.wait_for(self._condition.wait(), timeout=retry_at - now)
            
    def stop(self):
        self._running = False