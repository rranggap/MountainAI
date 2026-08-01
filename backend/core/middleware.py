import uuid
from contextvars import ContextVar
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# Context variable global untuk melacak request dalam thread/async context yang sama
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")

class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Ambil dari header jika dikirim klien, atau buat baru
        corr_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        correlation_id_var.set(corr_id)
        
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = corr_id
        return response