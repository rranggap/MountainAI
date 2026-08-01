import aiosqlite
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    _instance = None
    _db = None

    @classmethod
    async def get_db(cls, db_path: str = "mountain_ai.db"):
        if cls._db is None:
            cls._db = await aiosqlite.connect(db_path)
            cls._db.row_factory = aiosqlite.Row
            logger.info("Database connection established")
        return cls._db

    @classmethod
    async def close(cls):
        if cls._db:
            await cls._db.close()
            cls._db = None
            logger.info("Database connection closed")