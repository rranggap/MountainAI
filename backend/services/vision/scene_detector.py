import cv2
import numpy as np
import logging
from collections import deque
from dataclasses import dataclass
from enum import IntEnum
from typing import Final, TypeAlias
from numpy.typing import NDArray
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass(frozen=True, slots=True)
class FrameFeatures:
    hist: Histogram
    edge: Histogram
    frame: Frame

Frame: TypeAlias = NDArray[np.uint8]
Histogram: TypeAlias = NDArray[np.float32]

MODIFIED_Z_CONSTANT: Final = 0.6745
DEFAULT_ORB_FEATURES: Final = 500

@dataclass(frozen=True, slots=True)
class SceneWeights:
    hist: float
    orb: float
    edge: float

@dataclass(frozen=True, slots=True)
class SceneThreshold:
    scene: float
    transition: float

@dataclass(frozen=True, slots=True)
class SceneConfig:
    weights: SceneWeights
    threshold: SceneThreshold

class SceneResult(IntEnum):
    UNCHANGED = 0
    SCENE = 1
    TRANSITION = 2

DEFAULT_WEIGHTS: Final[SceneWeights] = SceneWeights(hist=0.5, orb=0.2, edge=0.3)
DEFAULT_THRESHOLDS: Final[SceneThreshold] = SceneThreshold(scene=-3.5, transition=-2.0)

class SceneDetector:
    def __init__(self, window: int = 5):
        if window <= 0:
            raise ValueError("Window size must be greater than zero.")
        self.window = window
        self.orb = cv2.ORB_create(nfeatures=DEFAULT_ORB_FEATURES)
        self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        self.hist_scores: deque[float] = deque(maxlen=window)
        self._cache: dict[bytes, Histogram] = {}

    def get_edge_hist(self, gray: Frame | bytes) -> Histogram:
        """Extracts normalized edge histogram from grayscale frame."""
        if isinstance(gray, bytes):
            if gray in self._cache:
                return self._cache[gray]
            gray_arr = np.frombuffer(gray, dtype=np.uint8).reshape((360, 640))
        else:
            gray_arr = gray

        if gray_arr.size == 0 or gray_arr.ndim != 2:
            raise ValueError("Invalid frame dimensions for edge detection.")
        edges = cv2.Canny(gray_arr, 100, 200)
        hist = cv2.calcHist([edges], [0], None, [256], [0, 256])
        cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
        res = hist.ravel().astype(np.float32)
        if isinstance(gray, bytes):
            self._cache[gray] = res
        return res

    def _get_orb_score(self, frame1: Frame, frame2: Frame) -> float:
        kp1, des1 = self.orb.detectAndCompute(frame1, None)
        kp2, des2 = self.orb.detectAndCompute(frame2, None)
        if des1 is None or des2 is None or len(des1) < 2 or len(des2) < 2:
            return 0.0
        
        matches = self.matcher.knnMatch(des1, des2, k=2)
        good = []
        for pair in matches:
            if len(pair) != 2:
                continue
            m, n = pair
            if m.distance < 0.75 * n.distance:
                good.append(m)
        return min(len(good) / max(len(kp1), len(kp2)), 1.0)

    def _calculate_score(self, prev: FrameFeatures, curr: FrameFeatures, cfg: SceneConfig) -> float:
        if prev.hist.shape != curr.hist.shape or prev.edge.shape != curr.edge.shape:
            raise ValueError("Feature dimensions mismatch.")
        if prev.frame.shape != curr.frame.shape:
            raise ValueError("Frame dimensions mismatch.")
        if prev.hist.size == 0 or curr.hist.size == 0:
            raise ValueError("Empty histogram provided.")
            
        hist_diff = cv2.compareHist(prev.hist, curr.hist, cv2.HISTCMP_CORREL)
        orb_score = self._get_orb_score(prev.frame, curr.frame)
        edge_diff = cv2.compareHist(prev.edge, curr.edge, cv2.HISTCMP_CORREL)
        
        return (
            cfg.weights.hist * hist_diff +
            cfg.weights.orb * orb_score +
            cfg.weights.edge * edge_diff
        )

    def _get_modified_z_score(self, score: float) -> float:
        self.hist_scores.append(score)
        if len(self.hist_scores) < self.window:
            return 0.0
        
        scores = np.asarray(self.hist_scores, dtype=np.float32)
        median = np.median(scores)
        mad = np.median(np.abs(scores - median))
        return MODIFIED_Z_CONSTANT * (score - median) / mad if mad != 0 else 0.0

    def detect_scene_change(self, prev: FrameFeatures, curr: FrameFeatures, cfg: SceneConfig | dict) -> SceneResult:
        """Detects scene changes based on weighted feature scores and modified Z-score."""
        if isinstance(cfg, dict):
            # Parse weights
            w_raw = cfg.get("weights")
            if isinstance(w_raw, SceneWeights):
                weights = w_raw
            elif isinstance(w_raw, dict):
                weights = SceneWeights(
                    hist=float(w_raw.get("hist", 0.33)),
                    orb=float(w_raw.get("orb", 0.33)),
                    edge=float(w_raw.get("edge", 0.34))
                )
            else:
                weights = SceneWeights(hist=0.33, orb=0.33, edge=0.34)

            # Parse threshold
            t_raw = cfg.get("threshold")
            if isinstance(t_raw, SceneThreshold):
                threshold = t_raw
            elif isinstance(t_raw, dict):
                threshold = SceneThreshold(
                    scene=float(t_raw.get("scene", -3.5)),
                    transition=float(t_raw.get("transition", -2.0))
                )
            else:
                threshold = SceneThreshold(scene=-3.5, transition=-2.0)

            cfg = SceneConfig(weights=weights, threshold=threshold)

        score = self._calculate_score(prev, curr, cfg)
        z_score = self._get_modified_z_score(score)
        
        logger.debug("Scene score=%.3f z=%.2f hist=%d", score, z_score, len(self.hist_scores))
        
        if z_score < cfg.threshold.scene:
            return SceneResult.SCENE
        if z_score < cfg.threshold.transition:
            return SceneResult.TRANSITION
        return SceneResult.UNCHANGED
