import cv2
from pathlib import Path
from typing import Final
from ultralytics import YOLO
from ultralytics.engine.results import Results, Boxes
from collections import defaultdict
from backend.logging_config import logger
from backend.models.yolo_result import (
    BoundingBox, Detection, BestFrame, FrameDetection, 
    ObjectSummary, YOLODetectionResult
)

class YOLOService:
    __slots__ = ("_model", "tracker_path", "output_dir", "debug")

    CONFIDENCE: Final = {
        "person": 0.45, "backpack": 0.20, "car": 0.30, "motorcycle": 0.30,
        "dog": 0.30, "bird": 0.30, "chair": 0.20, "bottle": 0.15, "cell phone": 0.15,
    }
    TARGETS: Final = {
        "person", "backpack", "car", "motorcycle", "dog", "bird", "chair", "bottle", "cell phone",
    }
    DEFAULT_FPS: Final = 30
    MIN_AREA_RATIO: Final = 0.0015
    MIN_PERSON_HEIGHT: Final = 0.08
    MIN_TENT_HEIGHT: Final = 0.10

    def __init__(self, model: YOLO | None = None, tracker_path: Path | None = None):
        root = Path(__file__).resolve().parents[2]
        self._model = model
        self.tracker_path = tracker_path or root / "configs" / "bytetrack_custom.yaml"
        self.output_dir = root / "temp"
        self.output_dir.mkdir(exist_ok=True)
        self.debug = False

    @property
    def model(self) -> YOLO:
        if self._model is None:
            from backend.ai.registry.model_registry import ModelRegistry
            self._model = ModelRegistry.get("yolo")
        return self._model

    def detect(self, video_path: str | Path) -> YOLODetectionResult:
        video = Path(video_path)
        if not video.exists(): raise FileNotFoundError(video)

        max_objects: defaultdict[str, int] = defaultdict(int)
        confidences: defaultdict[str, list[float]] = defaultdict(list)
        best_frames: dict[str, BestFrame] = {}
        detections: list[FrameDetection] = []

        results = list(self.model.track(source=str(video), tracker=str(self.tracker_path), persist=True, stream=True, verbose=False))
        logger.info("Frames tracked: %d", len(results))

        fps = self._get_fps(video)
        for frame_number, r in enumerate(results):
            detections.append(self._detect_frame(r, frame_number / fps, max_objects, confidences, best_frames))

        return YOLODetectionResult(
            summary=self._build_summary(max_objects, confidences, best_frames),
            frames=detections,
        )

    def _get_fps(self, video: Path) -> float:
        cap = cv2.VideoCapture(str(video))
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()
        return fps if fps > 0 else self.DEFAULT_FPS

    def _detect_frame(self, r: Results, timestamp: float, max_objects: dict[str, int], confidences: dict[str, list[float]], best_frames: dict[str, BestFrame]) -> FrameDetection:
        frame_objects: list[Detection] = []
        if r.boxes is not None:
            frame_h, frame_w = r.orig_shape
            frame_counter: defaultdict[str, int] = defaultdict(int)
            for box in r.boxes:
                detection = self._process_box(box, frame_h, frame_w, timestamp, r, best_frames, confidences)
                if detection:
                    frame_objects.append(detection)
                    frame_counter[detection.name] += 1
            for name, count in frame_counter.items():
                if count > max_objects[name]: max_objects[name] = count
        return FrameDetection(timestamp=timestamp, objects=frame_objects)

    def _process_box(self, box: Boxes, frame_h: int, frame_w: int, timestamp: float, r: Results, best_frames: dict[str, BestFrame], confidences: dict[str, list[float]]) -> Detection | None:
        name = self.model.names[int(box.cls)]
        conf = float(box.conf)
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        area = (x2 - x1) * (y2 - y1)
        height = y2 - y1

        if not self._is_valid_detection(name, conf, area, frame_h, frame_w, height): return None
        
        confidences[name].append(conf)
        self._update_best_frame(best_frames, name, conf, timestamp, r)
        if self.debug: logger.debug("Detected %s confidence %.2f", name, conf)
        
        return Detection(
            id=int(box.id.item()) if box.id is not None else None,
            name=name,
            confidence=round(conf, 2),
            bbox=BoundingBox(x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2))
        )

    def _build_summary(self, max_objects: dict[str, int], confidences: dict[str, list[float]], best_frames: dict[str, BestFrame]) -> dict[str, ObjectSummary]:
        return {
            name: ObjectSummary(
                count=max_objects[name],
                avg_confidence=round(sum(confidences[name]) / len(confidences[name]), 2),
                max_confidence=round(max(confidences[name]), 2),
                best_frame=best_frames.get(name)
            ) for name in max_objects
        }

    def _is_valid_detection(self, name: str, conf: float, area: float, frame_h: int, frame_w: int, height: float) -> bool:
        if name not in self.TARGETS or conf < self.CONFIDENCE.get(name, 0.25) or area < frame_h * frame_w * self.MIN_AREA_RATIO: return False
        if name == "person" and height < frame_h * self.MIN_PERSON_HEIGHT: return False
        if name == "tent" and height < frame_h * self.MIN_TENT_HEIGHT: return False
        return True

    def _update_best_frame(self, best_frames: dict[str, BestFrame], name: str, conf: float, timestamp: float, result: Results) -> None:
        if name not in best_frames or conf > best_frames[name].confidence:
            path = self.output_dir / f"best_{name}.jpg"
            result.save(filename=str(path))
            best_frames[name] = BestFrame(str(path), timestamp, round(conf, 2))
