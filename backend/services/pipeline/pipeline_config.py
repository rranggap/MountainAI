from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class PipelineConfig:
    max_workers: int = 4
    step_timeout: float = 30.0
    retry_count: int = 3
    enable_metrics: bool = True
    enable_events: bool = True
    enable_cache: bool = True
    enable_profiling: bool = False
    enable_plugin: bool = True
    enable_tracing: bool = False
    log_level: str = "INFO"
    auto_flush: bool = True