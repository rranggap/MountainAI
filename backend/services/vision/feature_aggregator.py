from dataclasses import dataclass, field
import numpy as np
from numpy.typing import NDArray
from typing import Final, Tuple
from .vision_metrics import FEATURE_COUNT, FEATURE_NAMES

AGGREGATED_METRIC_NAMES: Final[Tuple[str, ...]] = FEATURE_NAMES + ("scene_count", "transition_count")

@dataclass(frozen=True, slots=True)
class AggregatedVisionMetrics:
    brightness: float
    contrast: float
    blur: float
    saturation: float
    motion: float
    noise: float
    exposure: float
    wb: float
    scene_score: float
    scene_count: int
    transition_count: int

@dataclass(slots=True)
class FeatureAggregator:
    metrics: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(FEATURE_COUNT, dtype=np.float64)
    )
    frame_count: int = 0

    def update(self, metrics: NDArray[np.float32]) -> None:
        if metrics.shape != (FEATURE_COUNT,):
            raise ValueError(f"Expected metrics shape {(FEATURE_COUNT,)}, got {metrics.shape}")
        
        np.add(self.metrics, metrics, out=self.metrics, casting="unsafe")
        self.frame_count += 1

    def get_aggregated(self, scene_count: int, transition_count: int) -> AggregatedVisionMetrics:
        if self.frame_count == 0:
            zeros = (0.0,) * FEATURE_COUNT
            return AggregatedVisionMetrics(
                *zeros,
                scene_count,
                transition_count,
            )
        
        avg = self.metrics / self.frame_count
        return AggregatedVisionMetrics(
            *map(float, avg),
            scene_count,
            transition_count,
        )