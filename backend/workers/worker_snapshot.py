from dataclasses import dataclass, field
from typing import List
from backend.workers.health_models import WorkerHealth
from backend.workers.capability_models import WorkerCapability

@dataclass(frozen=True)
class WorkerSnapshot:
    worker_id: int
    health: WorkerHealth
    capability: WorkerCapability
    current_load: float
    loaded_models: frozenset[str]
    is_idle: bool
    version: int
