from dataclasses import dataclass, astuple
from typing import Final
import numpy as np
from numpy.typing import NDArray

FEATURE_NAMES: Final[tuple[str, ...]] = (
    "brightness",
    "contrast",
    "blur",
    "saturation",
    "motion",
    "noise",
    "exposure",
    "wb",
    "scene_score",
)

FEATURE_COUNT: Final[int] = len(FEATURE_NAMES)

@dataclass(frozen=True, slots=True)
class VisionMetrics:
    brightness: float
    contrast: float
    blur: float
    saturation: float
    motion: float
    noise: float
    exposure: float
    wb: float
    scene_score: float

    def to_array(self) -> NDArray[np.float32]:
        """Convert metrics to a float32 numpy array."""
        return np.asarray(astuple(self), dtype=np.float32)

    def as_tuple(self) -> tuple[float, ...]:
        """Return metrics as a tuple."""
        return astuple(self)
