from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class PipelineSnapshot:
    id: str
    status: str
    step: str
    progress: float
    message: str
    errors: list[str]
    warnings: list[str]
    fps: float
    elapsed: float
    eta: float