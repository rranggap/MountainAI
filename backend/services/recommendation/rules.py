from typing import Callable, List, Protocol
from backend.models.video_result import VideoResult

class RecommendationRule(Protocol):
    def condition(self, result: VideoResult) -> bool: ...
    def message(self, result: VideoResult) -> str: ...

class BrightnessRule:
    def condition(self, result: VideoResult) -> bool:
        return result.vision.metrics.brightness < 50 or result.vision.metrics.brightness > 200
    
    def message(self, result: VideoResult) -> str:
        return f"Tingkatkan pencahayaan sekitar {abs(125 - result.vision.metrics.brightness)}%."

class SubtitleRule:
    def condition(self, result: VideoResult) -> bool:
        return not result.ocr.has_text
    
    def message(self, result: VideoResult) -> str:
        return "Tambahkan subtitle pada 5 detik pertama untuk meningkatkan retensi."

class SceneCountRule:
    def condition(self, result: VideoResult) -> bool:
        return result.vision.scene_count < 3
    
    def message(self, result: VideoResult) -> str:
        return "Terlalu sedikit pergantian scene. Tambahkan lebih banyak potongan video."

class HookRule:
    def condition(self, result: VideoResult) -> bool:
        return result.hook_score < 60
    
    def message(self, result: VideoResult) -> str:
        return "Hook kurang menarik. Coba tampilkan aksi utama di 3 detik pertama."

class AudioRule:
    def condition(self, result: VideoResult) -> bool:
        return result.audio is not None and result.audio.noise_level > 0.5
    
    def message(self, result: VideoResult) -> str:
        return "Terlalu banyak noise audio. Gunakan filter noise reduction."

RECOMMENDATION_RULES: List[RecommendationRule] = [
    BrightnessRule(),
    SubtitleRule(),
    SceneCountRule(),
    HookRule(),
    AudioRule()
]
