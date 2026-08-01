from collections.abc import Mapping
from typing import Final, Literal, TypedDict

import numpy as np
from numpy.typing import NDArray

from backend.logging_config import logger
from backend.services.vision.feature_exporter import Metric

ContentKey = Literal["camping", "sunrise", "drone", "waterfall", "sabana"]
ScalarKey = Literal["hook", "quality", "motion", "lighting", "scene", "visual", "ocr"]


class RecommendationConfidence(TypedDict):
    """
    Confidence values produced by the vision pipeline.

    Scalar values:
        hook, quality, motion, lighting, scene, visual, ocr

    Content values:
        ("label", confidence)
    """
    hook: float
    quality: float
    motion: float
    lighting: float
    scene: float
    visual: float
    ocr: float
    camping: tuple[str, float]
    sunrise: tuple[str, float]
    drone: tuple[str, float]
    waterfall: tuple[str, float]
    sabana: tuple[str, float]


class FrameConfig(TypedDict):
    step: int


class ThresholdConfig(TypedDict):
    hook: float
    motion: float
    quality: float
    lighting_low: float
    lighting_medium: float
    scene: float


class RecommendationConfig(TypedDict):
    threshold: ThresholdConfig
    frame: FrameConfig


class RecommendationEngine:
    """
    Generate recommendations based on vision analysis.
    """

    DEFAULT_MAX_DURATION: Final[float] = 15.0
    CONTENT_THRESHOLD: Final[float] = 0.8
    CONTENT_RECOMMENDATIONS: Final[Mapping[ContentKey, str]] = {
        "camping": "Gunakan suara alam agar nuansa camping lebih kuat.",
        "sunrise": "Perkuat warna hangat menggunakan color grading.",
        "drone": "Tambahkan cinematic transition.",
        "waterfall": "Gunakan audio air terjun yang jernih.",
        "sabana": "Gunakan musik latar yang tenang.",
    }
    SCALAR_KEYS: Final[tuple[ScalarKey, ...]] = (
        "hook", "quality", "motion", "lighting", "scene", "visual", "ocr"
    )

    def __init__(self, config: RecommendationConfig):
        self.threshold = config["threshold"]
        self.frame_cfg = config["frame"]

        for key, value in self.threshold.items():
            if not isinstance(value, (int, float)):
                raise TypeError(f"Threshold '{key}' must be numeric.")
            if not 0 <= value <= 1:
                raise ValueError(f"Threshold '{key}' must be between 0 and 1.")

        if not isinstance(self.frame_cfg["step"], int):
            raise TypeError("Frame step must be an integer.")
        if self.frame_cfg["step"] <= 0:
            raise ValueError("Frame step must be greater than zero.")

    def get_recommendations(
        self,
        confidences: RecommendationConfidence,
        metrics: NDArray[np.floating],
        frame_count: int,
        fps: float,
        score: int,
    ) -> list[str]:
        """
        Generate list of actionable recommendations.

        Returns
        -------
        list[str]
            Ordered recommendations.
            First item always contains score summary.
        """
        if not isinstance(metrics, np.ndarray):
            raise TypeError("Metrics must be numpy.ndarray.")
        if metrics.ndim != 1:
            raise ValueError("Metrics must be 1-dimensional.")
        if metrics.shape[0] <= Metric.TRANSITION:
            raise ValueError("Metrics array is incomplete.")
        if not isinstance(score, int):
            raise TypeError("Score must be an integer.")
        if not 0 <= score <= 100:
            raise ValueError("Score must be between 0 and 100.")
        if frame_count < 0:
            raise ValueError("Frame count cannot be negative.")

        self._validate_confidences(confidences)

        recommendations: list[str] = [self._score_message(score)]

        self._check_hook(confidences, recommendations)
        self._check_motion(confidences, recommendations)
        self._check_quality(confidences, recommendations)
        self._check_lighting(confidences, recommendations)
        self._check_scene(confidences, recommendations)
        self._check_transition(metrics, recommendations)
        self._check_duration(frame_count, fps, recommendations)
        self._check_ocr(confidences, recommendations)
        self._check_content(confidences, recommendations)

        logger.debug("Generated %d recommendations", len(recommendations))

        return recommendations

    def _validate_confidences(self, c: RecommendationConfidence) -> None:
        for key in self.SCALAR_KEYS:
            if key not in c:
                raise KeyError(f"Missing confidence key: {key}")
            val = c[key]
            if not isinstance(val, (int, float)) or not 0 <= val <= 1:
                raise ValueError(f"{key} confidence out of range: {val}")

    def _score_message(self, score: int) -> str:
        if score >= 90:
            return f"Skor {score}: Video sangat potensial masuk FYP."
        if score >= 75:
            return f"Skor {score}: Video bagus, hanya perlu sedikit optimasi."
        return f"Skor {score}: Masih banyak ruang untuk peningkatan."

    def _check_hook(self, c: RecommendationConfidence, rec: list[str]) -> None:
        if c["hook"] <= self.threshold["hook"]:
            rec.append("Tambahkan hook yang menarik pada 3 detik pertama.")

    def _check_motion(self, c: RecommendationConfidence, rec: list[str]) -> None:
        if c.get("motion", 0.0) <= self.threshold["motion"]:
            rec.append("Video kurang stabil.")

    def _check_quality(self, c: RecommendationConfidence, rec: list[str]) -> None:
        if c["quality"] < self.threshold["quality"]:
            rec.append("Objek utama kurang jelas.")

    def _check_lighting(self, c: RecommendationConfidence, rec: list[str]) -> None:
        lighting = c["lighting"]
        if lighting < self.threshold["lighting_low"]:
            rec.append("Pencahayaan kurang optimal.")
        elif lighting < self.threshold["lighting_medium"]:
            rec.append("Sesuaikan exposure.")

    def _check_scene(self, c: RecommendationConfidence, rec: list[str]) -> None:
        if c["scene"] < self.threshold["scene"]:
            rec.append("Perbanyak variasi angle.")

    def _check_transition(self, metrics: NDArray[np.floating], rec: list[str]) -> None:
        if np.isclose(metrics[Metric.TRANSITION], 0):
            rec.append("Transisi terlalu sedikit.")

    def _check_duration(
        self,
        frame_count: int,
        fps: float,
        rec: list[str],
    ) -> None:
        if fps <= 0 or not np.isfinite(fps) or frame_count == 0:
            logger.warning("Invalid FPS (%f) or frame_count (%d)", fps, frame_count)
            return
        duration = (frame_count * self.frame_cfg["step"]) / fps
        if duration > self.DEFAULT_MAX_DURATION:
            rec.append("Durasi terlalu panjang.")

    def _check_ocr(self, c: RecommendationConfidence, rec: list[str]) -> None:
        if c["ocr"] == 0:
            rec.append("Tambahkan subtitle.")

    def _check_content(self, c: RecommendationConfidence, rec: list[str]) -> None:
        for key, message in self.CONTENT_RECOMMENDATIONS.items():
            _, confidence = c[key]
            if confidence > self.CONTENT_THRESHOLD:
                rec.append(message)