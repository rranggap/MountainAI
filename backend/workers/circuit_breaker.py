import time
from enum import Enum

class State(Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout=30):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = {}
        self.state = {}
        self.last_failure_time = {}

    def is_paused(self, name: str) -> bool:
        if self.state.get(name) == State.OPEN:
            if time.time() - self.last_failure_time.get(name, 0) > self.recovery_timeout:
                self.state[name] = State.HALF_OPEN
                return False
            return True
        return False

    def record_success(self, name: str):
        self.failures[name] = 0
        self.state[name] = State.CLOSED

    def record_failure(self, name: str):
        self.failures[name] = self.failures.get(name, 0) + 1
        self.last_failure_time[name] = time.time()
        if self.failures[name] >= self.failure_threshold:
            self.state[name] = State.OPEN