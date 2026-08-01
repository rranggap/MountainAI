from backend.models.video_result import VideoResult
from collections import Counter

class ContextBuilder:
    def build(self, video_result: VideoResult) -> str:
        sections = [
            self._metadata(video_result),
            self._metrics(video_result),
            self._objects(video_result),
            self._ocr(video_result)
        ]
        return "\n\n".join(sections)

    def _metadata(self, result: VideoResult) -> str:
        return f"METADATA:\nFilename: {result.metadata.filename}"

    def _metrics(self, result: VideoResult) -> str:
        return (f"METRICS:\n"
                f"Hook Score: {result.hook_score}\n"
                f"Engagement Score: {result.engagement_score}\n"
                f"Brightness: {result.vision.metrics.brightness}\n"
                f"Scene Count: {result.vision.scene_count}")

    def _objects(self, result: VideoResult) -> str:
        if not result.yolo or not hasattr(result.yolo, 'detections'):
            return "OBJECTS:\nTidak ada objek terdeteksi."
        
        counts = Counter(d.label for d in result.yolo.detections)
        sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        summary = "\n".join([f"{label}: {count}" for label, count in sorted_counts])
        return f"OBJECTS:\n{summary}"

    def _ocr(self, result: VideoResult) -> str:
        if not result.ocr:
            return "OCR CONTENT:\nTidak ada teks terdeteksi."
        
        text = getattr(result.ocr, 'summary', getattr(result.ocr, 'text', "Tidak ada teks terdeteksi."))
        return f"OCR CONTENT:\n{text}"