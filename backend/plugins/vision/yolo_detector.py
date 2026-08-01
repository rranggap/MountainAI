from ..base import Plugin

class YoloDetector(Plugin):
    def setup(self) -> None:
        # Initialize YOLO model here if needed
        pass

    def shutdown(self) -> None:
        # Clean up YOLO model resources here if needed
        pass

    def get_name(self) -> str:
        return "yolo_detector"

    def execute(self, video_path: str | None) -> list[str]:
        # Mock detection result containing tenda
        return ["tenda", "gunung", "awan"]
