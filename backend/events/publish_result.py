from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class PublishResult:
    handled: int = 0
    failed: int = 0
    skipped: int = 0
    duration_ms: float = 0.0

    @property
    def success(self) -> bool:
        return self.failed == 0
