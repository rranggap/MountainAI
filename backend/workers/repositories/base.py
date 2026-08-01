import aiosqlite
from abc import ABC

class BaseRepository(ABC):
    def __init__(self, db_path: str = "mountain_ai.db"):
        self.db_path = db_path

    async def _get_db(self):
        db = await aiosqlite.connect(self.db_path)
        db.row_factory = aiosqlite.Row
        return db