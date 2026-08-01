import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uuid

from backend.database.database import Base, async_engine, get_db

logger = logging.getLogger("mountainai.api")

def create_app(get_db_override=None) -> FastAPI:
    app = FastAPI(
        title="MountainAI Enterprise API",
        version="1.0.0",
        description="Platform AI Agentic berkinerja tinggi untuk pemrosesan Multimodal",
        docs_url="/api/docs", # URL Swagger UI
        redoc_url="/api/redoc",
    )

    # 1. Konfigurasi CORS (Cross-Origin Resource Sharing)
    # Di produksi, ganti "*" dengan daftar domain spesifik (misal: ["https://app.mountainai.com"])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )

    if get_db_override:
        app.dependency_overrides[get_db] = get_db_override

    # 2. Middleware Security Headers & Distributed Tracing (Correlation ID)
    @app.middleware("http")
    async def security_and_tracing_middleware(request: Request, call_next):
        # Generate atau ambil Correlation ID untuk tracing lintas layanan
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        request.state.correlation_id = correlation_id
        
        # Eksekusi rute selanjutnya
        response = await call_next(request)
        
        # Kembalikan ID ke klien dan tambahkan header keamanan
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    # 3. Global Exception Handler (Mencegah stack trace bocor ke frontend)
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error("Unhandled Exception: %s", str(exc), exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "Terjadi kesalahan internal pada server.",
                "correlation_id": getattr(request.state, "correlation_id", "unknown")
            }
        )

    # 4. Registrasi Router (Daftarkan router API Anda di sini)
    # Impor router di sini untuk memastikan mocking Celery sudah diterapkan
    from backend.api.routers import auth, analysis, jobs, health
    app.include_router(health.router, prefix="/api/v1/health", tags=["Health"])
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
    app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["Analysis"])
    app.include_router(jobs.router, prefix="/api/v1/jobs", tags=["Jobs"])

    return app

app = create_app()
