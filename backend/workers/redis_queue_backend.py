import json
import time
from redis.asyncio import Redis
from backend.workers.queue_backend import BaseQueueBackend
from backend.workers.task_status import TaskStatus

class RedisQueueBackend(BaseQueueBackend):
    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        self.redis = Redis.from_url(redis_url, decode_responses=True)
        self.queue_name = "mountain_ai:dag_tasks:pending"
        self.processing_queue = "mountain_ai:dag_tasks:processing"

    async def enqueue(self, task: dict):
        # O(1) time complexity, tidak ada database lock
        await self.redis.lpush(self.queue_name, json.dumps(task))
        # Simpan status di Hash Map terpisah untuk monitoring cepat
        await self.redis.hset(f"task_status:{task['id']}", "status", TaskStatus.PENDING)

    async def dequeue(self):
        # RPOPLPUSH (Reliable Queue Pattern)
        # Memindahkan task dari antrean 'pending' ke 'processing' secara atomik
        # Jika worker mati saat memproses, task tidak hilang.
        task_data = await self.redis.brpoplpush(
            self.queue_name, 
            self.processing_queue, 
            timeout=0 # Block until a task is available
        )
        
        if task_data:
            task = json.loads(task_data)
            await self.redis.hset(f"task_status:{task['id']}", "status", TaskStatus.PROCESSING)
            return task
        return None
        
    async def acknowledge(self, task_id: str):
        # Hapus dari antrean processing setelah sukses
        tasks = await self.redis.lrange(self.processing_queue, 0, -1)
        for t in tasks:
            if json.loads(t)['id'] == task_id:
                await self.redis.lrem(self.processing_queue, 1, t)
                break
        await self.redis.hset(f"task_status:{task_id}", "status", TaskStatus.COMPLETED)

    async def fail_task(self, task_id: str, error_msg: str):
        tasks = await self.redis.lrange(self.processing_queue, 0, -1)
        for t in tasks:
            task_dict = json.loads(t)
            if task_dict['id'] == task_id:
                # Pindahkan ke DLQ (Dead Letter Queue)
                await self.redis.lrem(self.processing_queue, 1, t)
                task_dict['error'] = error_msg
                task_dict['failed_at'] = time.time()
                await self.redis.lpush("mountain_ai:dag_tasks:dlq", json.dumps(task_dict))
                break
        
        await self.redis.hset(f"task_status:{task_id}", "status", TaskStatus.FAILED)