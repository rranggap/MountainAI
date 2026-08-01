import csv
import time
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path
from typing import Any, Final, Sequence

import numpy as np
from numpy.typing import NDArray

from backend.logging_config import logger

__all__ = ["FeatureExporter", "ExportResult", "Metric"]

@dataclass(frozen=True)
class ExportResult:
    path: Path
    rows_written: int
    elapsed: float

class Metric(IntEnum):
    """
    Index mapping for metrics array.
    """
    BRIGHTNESS = 0
    CONTRAST = 1
    SHARPNESS = 2
    SATURATION = 3
    MOTION = 4
    # Index 5-8 reserved for future metrics.
    SCENE = 9
    TRANSITION = 10

class FeatureExporter:
    CSV_HEADERS: Final[tuple[str, ...]] = (
        "video_id",
        "brightness",
        "contrast",
        "sharpness",
        "saturation",
        "motion",
        "scene",
        "transition",
    )
    MIN_METRIC_COUNT: Final[int] = 11

    def __init__(self, output_file: str | Path = "video_features.csv"):
        self.output_file = Path(output_file)
        if self.output_file.exists() and self.output_file.is_dir():
            raise IsADirectoryError(f"Path is a directory: {self.output_file}")
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

    @property
    def path(self) -> Path:
        return self.output_file

    def _build_row(self, video_name: str, metrics: NDArray[np.float64]) -> Sequence[str | float]:
        return (
            video_name,
            float(metrics[Metric.BRIGHTNESS]),
            float(metrics[Metric.CONTRAST]),
            float(metrics[Metric.SHARPNESS]),
            float(metrics[Metric.SATURATION]),
            float(metrics[Metric.MOTION]),
            float(metrics[Metric.SCENE]),
            float(metrics[Metric.TRANSITION]),
        )

    def export(
        self,
        video_id: str,
        metrics: NDArray[np.float64],
        summary: dict[str, Any] | None = None,
        objects: dict[str, Any] | None = None,
        labels: dict[str, int] | None = None,
    ) -> ExportResult:
        _ = (summary, objects, labels)
        start_time = time.perf_counter()

        if not video_id.strip():
            raise ValueError("Video ID cannot be empty.")

        if not isinstance(metrics, np.ndarray):
            raise TypeError("Metrics must be a numpy array.")
        if not np.issubdtype(metrics.dtype, np.floating):
            raise TypeError("Metrics must contain floating-point values.")
        if metrics.ndim != 1:
            raise ValueError("Metrics must be 1D array")
        if metrics.shape[0] < self.MIN_METRIC_COUNT:
            raise ValueError(f"Metrics array must contain at least {self.MIN_METRIC_COUNT} values.")
        if not np.isfinite(metrics).all():
            raise ValueError("Metrics contains NaN or Inf values.")

        video_name = Path(video_id).name
        logger.info("Exporting features: %s -> %s", video_name, self.output_file)

        try:
            file_exists = self.output_file.exists()
            row = self._build_row(video_name, metrics)
            if len(row) != len(self.CSV_HEADERS):
                raise RuntimeError("Header count does not match row length.")

            with self.output_file.open(
                "a",
                newline="",
                encoding="utf-8",
            ) as f:
                writer = csv.writer(
                    f, 
                    lineterminator="\n", 
                    quoting=csv.QUOTE_MINIMAL
                )
                if not file_exists:
                    writer.writerow(self.CSV_HEADERS)

                writer.writerow(row)
            
            elapsed = time.perf_counter() - start_time
            logger.info("Feature export completed.")
            return ExportResult(path=self.output_file, rows_written=1, elapsed=elapsed)
        except OSError:
            logger.exception("Failed to export features for %s", video_name)
            raise