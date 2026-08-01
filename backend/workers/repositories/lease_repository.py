import aiosqlite

class LeaseRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def _get_db(self):
        db = await aiosqlite.connect(self.db_path)
        db.row_factory = aiosqlite.Row
        return db

    async def heartbeat(self, task_id: str):
        db = await self._get_db()
        await db.execute("UPDATE task_queue SET claimed_until = datetime('now', '+30 seconds') WHERE id = ?", (task_id,))
        await db.commit()
        await db.close()

    async def release(self, task_id: str):
        db = await self._get_db()
        await db.execute("UPDATE task_queue SET status = 'PENDING', claimed_until = NULL WHERE id = ?", (task_id,))
        await db.commit()
        await db.close()