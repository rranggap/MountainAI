import aiosqlite
from typing import List

class PipelineRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def _get_db(self):
        db = await aiosqlite.connect(self.db_path)
        db.row_factory = aiosqlite.Row
        return db

    async def are_dependencies_met(self, dep_ids: List[str]) -> bool:
        if not dep_ids:
            return True
        db = await self._get_db()
        placeholders = ",".join(["?"] * len(dep_ids))
        async with db.execute(
            f"SELECT count(*) FROM task_queue WHERE id IN ({placeholders}) AND status != 'COMPLETED'",
            dep_ids
        ) as cursor:
            row = await cursor.fetchone()
            await db.close()
            return row[0] == 0