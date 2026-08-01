from collections.abc import Mapping
from typing import Final
from backend.logging_config import logger


class ScoreCalculator:
    """
    Calculate final video score based on weighted confidence values.
    """

    REQUIRED_KEYS: Final[tuple[str, ...]] = (
        "hook",
        "quality",
        "motion",
        "lighting",
        "scene",
        "visual",
    )
    
    MISSING_WEIGHT_MSG: Final = "Missing weight configuration"
    INVALID_TOTAL_WEIGHT_MSG: Final = "Total weight must be greater than zero."

    def __init__(self, config: Mapping[str, Mapping[str, float]]):
        try:
            self.weights: dict[str, float] = dict(config["weight"])
        except KeyError as exc:
            raise ValueError(self.MISSING_WEIGHT_MSG) from exc

        missing = [
            key for key in self.REQUIRED_KEYS
            if key not in self.weights
        ]

        if missing:
            raise ValueError(
                f"Missing weight(s): {', '.join(missing)}"
            )

        for key, value in self.weights.items():
            if value < 0:
                raise ValueError(f"Weight '{key}' must be >= 0.")

        self.total_weight = sum(self.weights.values())

        if self.total_weight <= 0:
            raise ValueError(self.INVALID_TOTAL_WEIGHT_MSG)

    def calculate_final_score(
        self,
        confidences: Mapping[str, float],
    ) -> int:
        """
        Calculate weighted score.

        Returns
        -------
        int
            Score between 0 and 100.
        """

        missing = [
            key for key in self.REQUIRED_KEYS
            if key not in confidences
        ]

        if missing:
            raise ValueError(
                f"Missing confidence(s): {', '.join(missing)}"
            )

        for key in self.REQUIRED_KEYS:
            value = confidences[key]
            if not 0.0 <= value <= 1.0:
                logger.warning("Confidence '%s' out of range: %f", key, value)

        score = sum(
            confidences[key] * self.weights[key]
            for key in self.REQUIRED_KEYS
        ) / self.total_weight

        score = max(0.0, min(score, 1.0))
        final_score = round(score * 100)

        logger.debug("Final score = %d", final_score)

        return final_score