from typing import Final

YOLO_MODEL: Final = "yolov8m.pt"

YOLO_TARGETS: Final = frozenset({
    "person",
    "car",
    "motorcycle",
    "dog",
    "bird",
    "chair",
    "bottle",
    "cell phone",
    "backpack",
})

YOLO_CONFIDENCE: Final = {
    "person": 0.45,
    "backpack": 0.20,
    "car": 0.30,
    "motorcycle": 0.30,
    "dog": 0.30,
    "bird": 0.30,
    "chair": 0.20,
    "bottle": 0.15,
    "cell phone": 0.15,
}

DEFAULT_FPS: Final = 30
MIN_AREA_RATIO: Final = 0.0015
MIN_PERSON_HEIGHT: Final = 0.08