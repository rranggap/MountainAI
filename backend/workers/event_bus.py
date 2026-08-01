import asyncio
from typing import Dict, List, Callable, Any, Optional, Tuple
from itertools import groupby

class EventBus:
    def __init__(self):
        # Store as (priority, callback)
        self.subscribers: Dict[str, List[Tuple[int, Callable]]] = {}

    def subscribe(self, event_type: str, callback: Callable, priority: int = 50):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append((priority, callback))
        # Keep sorted by priority descending
        self.subscribers[event_type].sort(key=lambda x: x[0], reverse=True)

    def unsubscribe(self, event_type: str, callback: Callable):
        if event_type in self.subscribers:
            self.subscribers[event_type] = [c for c in self.subscribers[event_type] if c[1] != callback]

    def clear(self, event_type: Optional[str] = None):
        if event_type:
            self.subscribers.pop(event_type, None)
        else:
            self.subscribers.clear()

    async def publish(self, event_type: str, data: Any):
        if event_type in self.subscribers:
            # Group by priority and execute groups sequentially, but callbacks within group in parallel
            for priority, group in groupby(self.subscribers[event_type], key=lambda x: x[0]):
                tasks = []
                for _, callback in group:
                    if asyncio.iscoroutinefunction(callback):
                        tasks.append(callback(data))
                    else:
                        # Wrap sync callback in task to run in event loop
                        tasks.append(asyncio.to_thread(callback, data))
                
                if tasks:
                    await asyncio.gather(*tasks)