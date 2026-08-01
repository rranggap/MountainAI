import asyncio
import time
from collections import defaultdict

class RateLimiter:
    def __init__(self, rpm=60):
        self.rpm = rpm
        self.locks = defaultdict(asyncio.Lock)
        self.last_call = defaultdict(float)

    async def wait(self, name: str):
        async with self.locks[name]:
            interval = 60.0 / self.rpm
            elapsed = time.time() - self.last_call[name]
            if elapsed < interval:
                await asyncio.sleep(interval - elapsed)
            self.last_call[name] = time.time()