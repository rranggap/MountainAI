import logging
from pathlib import Path
from typing import TypeAlias, cast
from collections.abc import Sequence
from backend.logging_config import logger
from backend.models.ocr_result import OCRResult, OCRFrameResult
from backend.ai.registry.model_registry import ModelRegistry

FramePath: TypeAlias = Path
TextList: TypeAlias = list[str]

class OCRService:
    __slots__ = ("_reader",)

    def __init__(self):
        self._reader = None

    @property
    def reader(self):
        if self._reader is None:
            if not ModelRegistry.has("easyocr"):
                raise RuntimeError(
                    "EasyOCR model has not been loaded. Call backend.ai.bootstrap.bootstrap() first."
                )
            self._reader = ModelRegistry.get("easyocr")
        return self._reader

    def detect(self, frames: Sequence[Path]) -> OCRResult:
        if not frames:
            logger.warning("No frames provided")
            return OCRResult(summary=[], frames=[])

        logger.info("Starting OCR detection on %d frames", len(frames))
        results: list[OCRFrameResult] = []
        summary: TextList = []

        for frame_path in frames:
            path = self._get_frame_path(frame_path)
            text = self._read_text(path)
            results.append(self._create_frame_result(path, text))
            summary.extend(text)

        return OCRResult(
            summary=self._process_summary(summary),
            frames=results
        )

    def _create_frame_result(self, frame: Path, text: TextList) -> OCRFrameResult:
        return OCRFrameResult(frame=str(frame), text=text)

    def _get_frame_path(self, path: Path) -> FramePath:
        p = path.resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Frame file not found: {p}")
        if p.suffix.lower() not in {".jpg", ".png", ".jpeg"}:
            raise ValueError(f"Unsupported format: {p.suffix}")
        return p

    def _read_text(self, frame_path: FramePath) -> TextList:
        try:
            result = self.reader.readtext(str(frame_path), detail=0)
            text = cast(TextList, result) if result else []
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug("Frame=%s Text=%d", frame_path.name, len(text))
            return text
        except Exception:
            logger.exception("OCR failed for frame %s", frame_path)
            return []

    def _process_summary(self, summary: TextList) -> TextList:
        seen = set()
        result: TextList = []
        for text in summary:
            key = " ".join(text.lower().split())
            if key and key not in seen:
                seen.add(key)
                result.append(text)
        return result
