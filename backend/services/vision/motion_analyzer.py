import cv2
import numpy as np
from typing import Final
from numpy.typing import NDArray
from backend.logging_config import logger

class MotionAnalyzer:
    """
    Motion analyzer using OpenCV DIS Optical Flow.
    Returns a robust motion score based on the 95th percentile of optical flow magnitude.
    """

    DEFAULT_PRESET: Final[int] = cv2.DISOPTICAL_FLOW_PRESET_FAST
    DEFAULT_PERCENTILE: Final[float] = 95.0
    VALID_PRESETS: Final[tuple[int, ...]] = (
        cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST,
        cv2.DISOPTICAL_FLOW_PRESET_FAST,
        cv2.DISOPTICAL_FLOW_PRESET_MEDIUM,
    )

    __slots__ = ("percentile", "dis")

    def __init__(
        self,
        preset: int = DEFAULT_PRESET,
        percentile: float = DEFAULT_PERCENTILE,
    ):
        if preset not in self.VALID_PRESETS:
            raise ValueError(f"Invalid preset. Must be one of {self.VALID_PRESETS}")
        if not (0 < percentile <= 100):
            raise ValueError("percentile must be between 0 and 100")

        self.percentile = percentile
        self.dis: cv2.DISOpticalFlow = cv2.DISOpticalFlow_create(preset)

    @staticmethod
    def _validate_frames(prev: NDArray[np.uint8], curr: NDArray[np.uint8]) -> None:
        if prev.size == 0 or curr.size == 0:
            raise ValueError("Frames cannot be empty")
        if prev.shape != curr.shape:
            raise ValueError("Frame dimensions do not match")
        if prev.ndim != 2 or curr.ndim != 2:
            raise ValueError("Frames must be grayscale")
        if prev.dtype != np.uint8 or curr.dtype != np.uint8:
            raise TypeError("Frames must be uint8 images")

    def get_motion_score(
        self,
        previous: NDArray[np.uint8] | None,
        current: NDArray[np.uint8],
    ) -> float:
        """
        Calculate motion score between two grayscale frames.
        Returns 0.0 if previous frame is None.
        """
        if previous is None:
            return 0.0

        self._validate_frames(previous, current)

        try:
            flow = self.dis.calc(previous, current, None)
            if flow is None:
                raise RuntimeError("Optical flow computation failed.")

            vx = flow[..., 0]
            vy = flow[..., 1]
            magnitude = cv2.magnitude(vx, vy)
            
            score = float(np.percentile(magnitude, self.percentile))
            logger.debug(
                "OpticalFlow percentile %.1f score %.3f",
                self.percentile,
                score,
            )
            return score

        except Exception:
            logger.exception("Failed to compute motion score")
            raise