from dataclasses import dataclass

@dataclass(frozen=True)
class SchedulerWeights:
    model_affinity_weight: float = 0.3
    load_weight: float = 0.2
    latency_weight: float = 0.2
    health_weight: float = 0.2
    THROUGHPUT_WEIGHT: float = 0.15
    SUCCESS_RATE_WEIGHT: float = 0.15
    BASE_SCORE_WEIGHT: float = 0.1

DEFAULT_WEIGHTS = SchedulerWeights()

@dataclass(frozen=True)
class SchedulerConfig:
    # Latency thresholds in ms
    MAX_EXECUTION_LATENCY_MS: float = 5000.0
    MAX_QUEUE_DELAY_MS: float = 2000.0
    
    # Resource thresholds
    GPU_TEMP_THRESHOLD: float = 85.0
    VRAM_USAGE_THRESHOLD: float = 0.9
    CPU_USAGE_THRESHOLD: float = 0.9
    GPU_USAGE_THRESHOLD: float = 0.9
    MEMORY_USAGE_THRESHOLD: float = 0.9
    MAX_THROUGHPUT: float = 10.0

    # Cooldown / Fairness
    COOLDOWN_SECONDS: float = 5.0
    COOLDOWN_PENALTY: float = 0.15
    HYSTERESIS_THRESHOLD: float = 0.03
    LRU_BONUS: float = 0.05
    LRU_DECAY_SECONDS: float = 30.0
    
