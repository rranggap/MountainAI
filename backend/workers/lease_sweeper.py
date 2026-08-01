import asyncio
import logging
from datetime import datetime
from backend.workers.state_machine import TaskStateMachine

logger = logging.getLogger(__name__)

class LeaseSweeper:
    def __init__(self, queue, interval=30):
        self.queue = queue
        self.interval = interval
        self._running = False
        self.state_machine = TaskStateMachine()

    async def start(self):
        self._running = True
        asyncio.create_task(self._run_loop())

    async def _run_loop(self):
        while self._running:
            await self._sweep()
            await asyncio.sleep(self.interval)

    async def _sweep(self):
        db = await self.queue.backend._get_db()
        now = datetime.utcnow().isoformat()
        
        async with db.execute(
            "SELECT id FROM task_queue WHERE status = 'RUNNING' AND claimed_until < ?",
            (now,)
        ) as cursor:
            zombie_tasks = [row["id"] async for row in cursor]
            
        for task_id in zombie_tasks:
            logger.warning(f"Zombie task detected: {task_id}. Transitioning state.")
            
            # Transition: RUNNING -> LEASE_EXPIRED -> REQUEUED -> PENDING
            await self.state_machine.transition(task_id, "LEASE_EXPIRED")
            await self.state_machine.transition(task_id, "REQUEUED")
            await self.state_machine.transition(task_id, "PENDING")
            
            if self.queue.event_bus:
                await self.queue.event_bus.publish("task_requeued", {"task_id": task_id})

    def stop(self):
        self._running = False