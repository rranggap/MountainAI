import logging
import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from typing import AsyncGenerator

logger = logging.getLogger("mountainai.database")

# Konfigurasi URL Database (Mendukung Async SQLite atau PostgreSQL via aiosqlite / asyncpg)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./database/sqlite.db")
if os.getenv("TESTING"):
    DATABASE_URL = "sqlite+aiosqlite:///:memory:"

def get_async_engine(database_url: str):
    """Inisialisasi Async Engine dengan proteksi connection stale (pool_pre_ping)."""
    return create_async_engine(
        database_url,
        echo=False,
        future=True,
        pool_pre_ping=True,  # Memastikan koneksi yang terputus di-refresh secara otomatis
    )

def get_async_session_local(engine):
    """Pembuat Sesi Asinkron (AsyncSessionLocal)."""
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )

async_engine = get_async_engine(DATABASE_URL)
AsyncSessionLocal = get_async_session_local(async_engine)

# 3. Base declaratif untuk mendefinisikan model tabel ORM
Base = declarative_base()

# Import all models to ensure Base.metadata knows about them
import backend.models
print(f"Tables known to Base.metadata in database.py: {list(Base.metadata.tables.keys())}")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency FastAPI untuk menyediakan sesi database asinkron per request.
    Menjamin sesi otomatis melakukan commit, rollback saat terjadi galat, 
    serta menutup koneksi di blok finally untuk mencegah connection leaks.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error("Database session rollback akibat error: %s", str(e))
            raise
        finally:
            await session.close()
