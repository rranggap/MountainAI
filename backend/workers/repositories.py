from backend.workers.storage import SQLiteStorage

class TaskRepository:
    def __init__(self, storage: SQLiteStorage):
        self.storage = storage

    async def save(self, task):
        await self.storage.save_task(task)

    async def update_status(self, task_id: str, status: str, claimed_until: str = None):
        await self.storage.update_status(task_id, status, claimed_until)

    async def claim_next(self):
        return await self.storage.claim_next()

    async def delete(self, task_id: str):
        await self.storage.delete(task_id)

    async def recover_orphans(self, threshold: str):
        await self.storage.recover_orphans(threshold)

    async def list_by_status(self, status: str):
        return await self.storage.list_tasks(status)