import cv2
import numpy as np
from typing import Final
from numpy.typing import NDArray
from sklearn.cluster import MiniBatchKMeans
from backend.logging_config import logger

H_BINS: Final[int] = 50
S_BINS: Final[int] = 60
DEFAULT_CLUSTERS: Final[int] = 5
DEFAULT_RANDOM_STATE: Final[int] = 42
DEFAULT_KMEANS_INIT: Final[int] = 10

class ColorAnalyzer:
    __slots__ = ("random_state", "_cache")

    def __init__(self, random_state: int = DEFAULT_RANDOM_STATE):
        self.random_state = random_state
        self._cache: dict[bytes, NDArray[np.float32]] = {}

    @staticmethod
    def _validate_hsv(hsv: NDArray[np.uint8]) -> None:
        if hsv.size == 0 or hsv.ndim != 3 or hsv.shape[2] != 3:
            raise ValueError("Invalid HSV frame dimensions")

    def get_hsv_hist(self, hsv: NDArray[np.uint8] | bytes) -> NDArray[np.float32]:
        """Compute normalized HSV histogram."""
        if isinstance(hsv, bytes):
            if hsv in self._cache:
                return self._cache[hsv]
            hsv_arr = np.frombuffer(hsv, dtype=np.uint8).reshape((360, 640, 3))
        else:
            hsv_arr = hsv

        self._validate_hsv(hsv_arr)
        logger.debug("Computing HSV histogram")
        
        hist = cv2.calcHist(
            [hsv_arr],
            [0, 1],
            None,
            [H_BINS, S_BINS],
            [0, 180, 0, 256],
        )
        if hist is None:
            raise RuntimeError("Failed to compute histogram.")
            
        logger.debug("Histogram size=%d", hist.size)
        res = cv2.normalize(hist, None).ravel().astype(np.float32)
        if isinstance(hsv, bytes):
            self._cache[hsv] = res
        return res

    def get_dominant_colors(
        self,
        hsv: NDArray[np.uint8] | bytes,
        k: int = DEFAULT_CLUSTERS,
    ) -> NDArray[np.float32]:
        """Extract dominant colors (Hue channel) using MiniBatchKMeans."""
        if isinstance(hsv, bytes):
            hsv_arr = np.frombuffer(hsv, dtype=np.uint8).reshape((360, 640, 3))
        else:
            hsv_arr = hsv
        self._validate_hsv(hsv_arr)
        if k <= 0:
            raise ValueError("k must be greater than 0")

        pixels = hsv_arr.reshape(-1, 3).astype(np.float32)
        k = max(1, min(k, len(pixels)))
        
        logger.debug("Extracting dominant colors (clusters=%d, pixels=%d)", k, len(pixels))
        kmeans = MiniBatchKMeans(
            n_clusters=k,
            n_init=DEFAULT_KMEANS_INIT,
            random_state=self.random_state,
        )
        kmeans.fit(pixels)
        return kmeans.cluster_centers_[:, 0].astype(np.float32)

    def get_wb_score(self, hsv: NDArray[np.uint8] | bytes) -> float:
        """Return white-balance score (0=bad, 1=ideal)."""
        if isinstance(hsv, bytes):
            hsv_arr = np.frombuffer(hsv, dtype=np.uint8).reshape((360, 640, 3))
        else:
            hsv_arr = hsv
        self._validate_hsv(hsv_arr)
        
        mean_saturation = float(hsv_arr[:, :, 1].mean())
        score = 1.0 - mean_saturation / 255.0
        return float(np.clip(score, 0.0, 1.0))
