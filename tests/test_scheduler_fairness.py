import pytest
import asyncio
import time
from backend.workers.scheduling_policy import SchedulingPolicy, CooldownConfig
from backend.workers.worker_snapshot import WorkerSnapshot
from backend.workers.health_models import WorkerHealth, GPUHealth, CPUHealth, MemoryHealth
from backend.workers.capability_models import WorkerCapability
from backend.workers.metrics_registry import MetricsRegistry

@pytest.mark.anyio
async def test_scheduling_cooldown_lru_hysteresis():
    # Setup registry and policy
    registry = MetricsRegistry()
    config = CooldownConfig(
        cooldown_seconds=1.0,
        cooldown_penalty=0.2,
        hysteresis_threshold=0.05,
        lru_bonus=0.1,
        lru_decay_seconds=2.0
    )
    policy = SchedulingPolicy(metrics=registry, cooldown_config=config)

    # Setup 2 workers: Worker 1 and Worker 2
    # Both have identical health & capabilities
    health = WorkerHealth(
        cpu=CPUHealth(usage=0.1),
        memory=MemoryHealth(usage=0.1),
        gpu=GPUHealth(usage=0.1, temp_c=40.0, vram_used=500.0, vram_total=8000.0)
    )
    cap = WorkerCapability(supported_models=["yolo"])

    snap_a = WorkerSnapshot(
        worker_id=1,
        health=health,
        capability=cap,
        current_load=0.1,
        loaded_models=frozenset(["yolo"]),
        is_idle=True,
        version=1
    )

    snap_b = WorkerSnapshot(
        worker_id=2,
        health=health,
        capability=cap,
        current_load=0.1,
        loaded_models=frozenset(["yolo"]),
        is_idle=True,
        version=1
    )

    snapshots = [snap_a, snap_b]

    # Initial select - they are identical. Let's record metrics
    await registry.record_completed_task("1", 100) # sets up default/similar metrics
    await registry.record_completed_task("2", 100)

    # First select.
    # Worker 1 gets selected because both are equal, and policy selects the first top score.
    selected = await policy.select(snapshots, requirements={"models": ["yolo"]})
    assert selected is not None
    first_choice = selected.worker_id

    # Immediately select again. The first choice worker is now on cooldown, so the other worker must be selected.
    selected_2 = await policy.select(snapshots, requirements={"models": ["yolo"]})
    assert selected_2 is not None
    assert selected_2.worker_id != first_choice


@pytest.mark.anyio
async def test_hysteresis_and_lru():
    registry = MetricsRegistry()
    # High hysteresis threshold: 0.15. High penalty: 0.4.
    config = CooldownConfig(
        cooldown_seconds=0.2,
        cooldown_penalty=0.4,
        hysteresis_threshold=0.15,
        lru_bonus=0.1,
        lru_decay_seconds=0.5
    )
    policy = SchedulingPolicy(metrics=registry, cooldown_config=config)

    # Worker 1 is slightly better than Worker 2
    # Worker 1: CPU usage 0.1. Worker 2: CPU usage 0.2.
    health_1 = WorkerHealth(
        cpu=CPUHealth(usage=0.1),
        memory=MemoryHealth(usage=0.1),
        gpu=GPUHealth(usage=0.1, temp_c=40.0, vram_used=500.0, vram_total=8000.0)
    )
    health_2 = WorkerHealth(
        cpu=CPUHealth(usage=0.2),
        memory=MemoryHealth(usage=0.1),
        gpu=GPUHealth(usage=0.1, temp_c=40.0, vram_used=500.0, vram_total=8000.0)
    )
    cap = WorkerCapability(supported_models=["yolo"])

    snap_1 = WorkerSnapshot(
        worker_id=1,
        health=health_1,
        capability=cap,
        current_load=0.1,
        loaded_models=frozenset(["yolo"]),
        is_idle=True,
        version=1
    )

    snap_2 = WorkerSnapshot(
        worker_id=2,
        health=health_2,
        capability=cap,
        current_load=0.1,
        loaded_models=frozenset(["yolo"]),
        is_idle=True,
        version=1
    )

    # Initial selection: Worker 1 should win because it has lower CPU usage (0.1 vs 0.2)
    selected = await policy.select([snap_1, snap_2], requirements={"models": ["yolo"]})
    assert selected.worker_id == 1

    # Now, Worker 1 has been dispatched.
    # It is on cooldown, so it gets a penalty of 0.4.
    # Score 1: base (approx 0.9) - 0.4 = 0.5.
    # Score 2: base (approx 0.8).
    # Since difference (0.8 - 0.5 = 0.3) is larger than hysteresis threshold (0.15), the selection switches to Worker 2.
    selected_2 = await policy.select([snap_1, snap_2], requirements={"models": ["yolo"]})
    assert selected_2.worker_id == 2

    # Wait for cooldown to expire (0.25 seconds)
    await asyncio.sleep(0.25)

    # Both cooldowns expired.
    # Worker 1 is slightly better. Let's see if it selects Worker 1 again.
    selected_3 = await policy.select([snap_1, snap_2], requirements={"models": ["yolo"]})
    assert selected_3.worker_id == 1