import time
from typing import Any, Callable, Dict

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.last_failure_time = 0
        self.is_open = False
        
        # Stats
        self.total_calls = 0
        self.total_failures = 0
        self.success_streak = 0
        self.last_error = None
        self.trip_count = 0

    def get_stats(self) -> Dict[str, Any]:
        return {
            "is_open": self.is_open,
            "failure_rate": (self.total_failures / self.total_calls) if self.total_calls > 0 else 0,
            "last_error": str(self.last_error) if self.last_error else None,
            "trip_count": self.trip_count,
            "success_streak": self.success_streak
        }

    def execute(self, provider_name: str, func: Callable) -> Any:
        self.total_calls += 1
        if self.is_open:
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.is_open = False
                self.failures = 0
            else:
                raise RuntimeError(f"Circuit breaker open for {provider_name}")

        try:
            result = func()
            self.failures = 0
            self.success_streak += 1
            return result
        except Exception as e:
            self.failures += 1
            self.total_failures += 1
            self.success_streak = 0
            self.last_error = e
            self.last_failure_time = time.time()
            if self.failures >= self.failure_threshold:
                self.is_open = True
                self.trip_count += 1
            raise e