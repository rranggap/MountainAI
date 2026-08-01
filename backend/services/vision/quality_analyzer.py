import cv2
import numpy as np
from typing import Final, TypeAlias
from numpy.typing import NDArray
from backend.logging_config import logger

Frame: TypeAlias = NDArray[np.uint8]

class QualityAnalyzer:
    """
    Analyze image quality metrics.
    Metrics: Blur, Noise, Exposure.
    """

    SOBEL_DEPTH: Final[int] = cv2.CV_64F
    SOBEL_KERNEL: Final[int] = 3
    IDEAL_EXPOSURE: Final[float] = 128.0

    __slots__ = ()

    @staticmethod
    def _validate(gray: Frame) -> None:
        if gray.size == 0:
            raise ValueError("Image is empty")
        if gray.ndim != 2:
            raise ValueError("Image must be grayscale")
        if gray.dtype != np.uint8:
            raise TypeError("Image must be uint8")

    def get_blur_score(self, gray: Frame) -> float:
        """Estimate blur using Sobel gradient magnitude."""
        self._validate(gray)
        try:
            sobel_x = cv2.Sobel(gray, self.SOBEL_DEPTH, 1, 0, ksize=self.SOBEL_KERNEL)
            sobel_y = cv2.Sobel(gray, self.SOBEL_DEPTH, 0, 1, ksize=self.SOBEL_KERNEL)
            magnitude = cv2.magnitude(sobel_x, sobel_y)
            score = float(magnitude.mean())
            logger.debug("Blur score=%.3f", score)
            return score
        except Exception:
            logger.exception("Failed to compute blur score")
            raise

    def get_noise_score(self, gray: Frame) -> float:
        """Robust noise estimation using Median Absolute Deviation (MAD)."""
        self._validate(gray)
        try:
            median = np.median(gray)
            gray_float = gray.astype(np.float32)
            mad = float(np.median(np.abs(gray_float - median)))
            logger.debug("Noise score=%.3f", mad)
            return mad
        except Exception:
            logger.exception("Failed to compute noise score")
            raise

    def get_exposure_score(self, gray: Frame) -> float:
        """Exposure score (0.0 to 1.0)."""
        self._validate(gray)
        try:
            brightness = float(gray.mean())
            score = np.clip(
                1.0 - abs(brightness - self.IDEAL_EXPOSURE) / self.IDEAL_EXPOSURE,
                0.0,
                1.0,
            )
            logger.debug("Exposure score=%.3f", score)
            return float(score)
        except Exception:
            logger.exception("Failed to compute exposure score")
            raise