import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import heapq
from backend.workers.worker_snapshot import WorkerSnapshot
from backend.workers.scheduler_scoring import WorkerScore
from backend.workers.metrics_registry import MetricsRegistry


@dataclass
class CooldownConfig:
    """Configuration for worker selection fairness."""
    # Cooldown: temporary score penalty after dispatch
    cooldown_seconds: float = 5.0         # how long the penalty lasts
    cooldown_penalty: float = 0.15        # score reduction during cooldown (0-1)
    
    # Hysteresis: require meaningful score gap before switching workers
    hysteresis_threshold: float = 0.03    # minimum score difference to switch
    
    # LRU bonus: reward workers that haven't been used recently
    lru_bonus: float = 0.05              # bonus for least-recently-used worker
    lru_decay_seconds: float = 30.0       # time after which LRU bonus is fully applied


@dataclass
class SchedulingPolicy:
    metrics: MetricsRegistry
    cooldown_config: CooldownConfig = field(default_factory=CooldownConfig)
    
    def __post_init__(self):
        # worker_id -> timestamp of last dispatch
        self._last_dispatched: OrderedDict[str, float] = OrderedDict()
        # worker_id of last selected worker (for hysteresis)
        self._last_selected: Optional[str] = None

    def _cooldown_penalty(self, worker_id: str, now: float) -> float:
        """Return score penalty if worker was recently dispatched to."""
        last_time = self._last_dispatched.get(worker_id)
        if last_time is None:
            return 0.0
        elapsed = now - last_time
        if elapsed >= self.cooldown_config.cooldown_seconds:
            return 0.0
        # Linear decay: full penalty at t=0, zero at t=cooldown_seconds
        ratio = 1.0 - (elapsed / self.cooldown_config.cooldown_seconds)
        return self.cooldown_config.cooldown_penalty * ratio

    def _lru_bonus(self, worker_id: str, now: float) -> float:
        """Return bonus for workers not used recently (LRU preference)."""
        last_time = self._last_dispatched.get(worker_id)
        if last_time is None:
            # Never dispatched = full bonus
            return self.cooldown_config.lru_bonus
        elapsed = now - last_time
        if elapsed >= self.cooldown_config.lru_decay_seconds:
            return self.cooldown_config.lru_bonus
        # Linear ramp: 0 at t=0, full bonus at t=lru_decay_seconds
        ratio = elapsed / self.cooldown_config.lru_decay_seconds
        return self.cooldown_config.lru_bonus * ratio

    def record_dispatch(self, worker_id: str):
        """Record that a worker was dispatched to (call after successful dispatch)."""
        now = time.monotonic()
        # Move to end of OrderedDict (most recent)
        self._last_dispatched.pop(worker_id, None)
        self._last_dispatched[worker_id] = now
        self._last_selected = worker_id
        
        # Prune old entries (older than 2x lru_decay_seconds)
        cutoff = now - (self.cooldown_config.lru_decay_seconds * 2)
        while self._last_dispatched:
            oldest_key = next(iter(self._last_dispatched))
            if self._last_dispatched[oldest_key] < cutoff:
                self._last_dispatched.pop(oldest_key)
            else:
                break

    async def select_top_n(self, snapshots: List[WorkerSnapshot], n: int = 3, requirements: dict = None) -> List[WorkerSnapshot]:
        """
        Return top N workers with cooldown, LRU bonus, and hysteresis applied.
        """
        now = time.monotonic()
        heap = []
        
        target_model = requirements.get("model_name") if requirements else None
        
        for snapshot in snapshots:
            if requirements and not snapshot.capability.matches(requirements):
                continue

            wid = str(snapshot.worker_id)
            metrics = await self.metrics.get_worker_metrics(wid)
            
            base_score = WorkerScore(
                worker_id=wid,
                base_score=1.0,
                metrics=metrics,
                health=snapshot.health,
                loaded_models=snapshot.loaded_models,
                target_model=target_model
            ).calculate()
            
            # Apply cooldown penalty and LRU bonus
            adjusted_score = (
                base_score 
                - self._cooldown_penalty(wid, now) 
                + self._lru_bonus(wid, now)
            )
            
            heapq.heappush(heap, (-adjusted_score, base_score, wid, snapshot))
            
        # Apply hysteresis: if last_selected is still competitive, prefer it
        top_n = []
        for _ in range(min(n, len(heap))):
            neg_adj, base, wid, snapshot = heapq.heappop(heap)
            top_n.append((neg_adj, base, wid, snapshot))
        
        if len(top_n) >= 2 and self._last_selected is not None:
            best_neg, best_base, best_wid, best_snap = top_n[0]
            
            # Check if the previously selected worker is in top N
            for i in range(1, len(top_n)):
                _, _, cand_wid, _ = top_n[i]
                if cand_wid == self._last_selected:
                    # If score difference is within hysteresis threshold, prefer the incumbent
                    score_diff = (-top_n[i][0]) - (-best_neg)  # positive if incumbent is worse
                    if abs(score_diff) < self.cooldown_config.hysteresis_threshold:
                        # Swap: prefer incumbent to avoid unnecessary switching
                        top_n[0], top_n[i] = top_n[i], top_n[0]
                    break
        
        return [snap for (_, _, _, snap) in top_n]

    async def select(self, snapshots: List[WorkerSnapshot], requirements: dict = None) -> Optional[WorkerSnapshot]:
        top = await self.select_top_n(snapshots, n=1, requirements=requirements)
        if top:
            selected = top[0]
            self.record_dispatch(str(selected.worker_id))
            return selected
        return None