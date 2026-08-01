from dataclasses import dataclass

@dataclass
class RetryPolicy:
    max_retries: int = 3
    backoff_factor: float = 1.5
    retryable_exceptions: tuple = (Exception,)