class WorkerError(Exception):
    """Base class for worker errors."""
    pass

class RetryableError(WorkerError):
    """Errors that can be retried (e.g., GPU OOM, transient network)."""
    pass

class FatalError(WorkerError):
    """Errors that should go straight to DLQ (e.g., File Not Found, Invalid Input)."""
    pass