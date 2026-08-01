from typing import Type
from backend.events.event import Event
from backend.events.event_handler import EventHandler
from backend.events.registry import EventRegistry

class SubscriptionManager:
    def __init__(self, registry: EventRegistry):
        self._registry = registry

    def subscribe(self, event_type: Type[Event], handler: EventHandler, priority: int = 100):
        self._registry.register(event_type, handler, priority)

    def unsubscribe(self, event_type: Type[Event], handler: EventHandler):
        self._registry.unregister(event_type, handler)

    def unsubscribe_all(self, handler: EventHandler):
        self._registry.unregister_all(handler)