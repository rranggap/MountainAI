import bisect
from collections import defaultdict
from typing import Type, List, Dict, Tuple
from threading import RLock
from backend.events.event import Event
from backend.events.event_handler import EventHandler

class EventRegistry:
    def __init__(self):
        self._handlers: Dict[Type[Event], List[Tuple[int, EventHandler]]] = defaultdict(list)
        self._lock = RLock()

    def register(self, event_type: Type[Event], handler: EventHandler, priority: int):
        with self._lock:
            bisect.insort(self._handlers[event_type], (priority, handler), key=lambda x: x[0])

    def unregister(self, event_type: Type[Event], handler: EventHandler):
        with self._lock:
            if event_type in self._handlers:
                self._handlers[event_type] = [h for h in self._handlers[event_type] if h[1] != handler]
                if not self._handlers[event_type]:
                    del self._handlers[event_type]

    def unregister_all(self, handler: EventHandler):
        with self._lock:
            for event_type in list(self._handlers.keys()):
                self._handlers[event_type] = [h for h in self._handlers[event_type] if h[1] != handler]
                if not self._handlers[event_type]:
                    del self._handlers[event_type]

    def get_handlers(self, event_type: Type[Event]) -> List[EventHandler]:
        with self._lock:
            handlers = list(self._handlers[event_type])
            global_handlers = list(self._handlers[Event])
            
            all_handlers = sorted(handlers + global_handlers, key=lambda x: x[0])
            
            seen = set()
            result = []
            for _, handler in all_handlers:
                h_id = id(handler)
                if h_id not in seen:
                    seen.add(h_id)
                    result.append(handler)
            return result

    @property
    def handler_count(self) -> int:
        with self._lock:
            return sum(len(handlers) for handlers in self._handlers.values())

    @property
    def registered_events(self) -> List[Type[Event]]:
        with self._lock:
            return list(self._handlers.keys())
