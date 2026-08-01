class GeminiError(RuntimeError):
    """Base exception for Gemini service."""


class UploadFailedError(GeminiError):
    """Raised when video upload fails."""


class ProcessingTimeoutError(GeminiError):
    """Raised when video processing exceeds timeout."""


class EmptyResponseError(GeminiError):
    """Raised when Gemini returns an empty response."""


class InvalidApiKeyError(GeminiError):
    """Raised when API key is invalid."""


__all__ = [
    "GeminiError",
    "UploadFailedError",
    "ProcessingTimeoutError",
    "EmptyResponseError",
    "InvalidApiKeyError",
]