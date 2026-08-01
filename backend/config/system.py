from typing import Final

SUPPORTED_VIDEO_EXTENSIONS: Final = frozenset({".mp4", ".mov", ".avi", ".mkv"})
THREAD_WORKERS: Final = 3
FRAME_STEP: Final = 1
SCENE_WINDOW: Final = 30