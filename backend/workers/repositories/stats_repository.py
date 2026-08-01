import aiosqlite

class StatsRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def _get_db(self):
        db = await aiosqlite.connect(self.db_path)
        db.row_factory = aiosqlite.Row
        return db

    async def get_stats(self) -> dict:
        db = await self._get_db()
        stats = {}
        async with db.execute("SELECT status, count(*) as count FROM task_queue GROUP BY status") as cursor:
            async for row in cursor:
                stats[row["status"]] = row["count"]
        
        stats["by_type"] = {}
        async with db.execute("SELECT task_type, count(*) as count FROM task_queue GROUP BY task_type") as cursor:
            async for row in cursor:
                stats["by_type"][row["task_type"]] = row["count"]
        await db.close()
        return stats