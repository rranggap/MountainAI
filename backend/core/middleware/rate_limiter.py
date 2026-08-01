import time
from typing import Dict

class RateLimiter:
    def __init__(self, limits: Dict[str, int]):
        self.limits = limits
        self.history: Dict[str, list] = {name: [] for name in limits}

    def check(self, provider_name: str):
        if provider_name not in self.limits:
            return

        now = time.time()
        limit = self.limits[provider_name]
        
        # Filter history for this provider (assuming 60s period for RPM)
        self.history[provider_name] = [t for t in self.history[provider_name] if now - t < 60]
        
        if len(self.history[provider_name]) >= limit:
            raise RuntimeError(f"Rate limit exceeded for {provider_name}")
        
        self.history[provider_name].append(now)