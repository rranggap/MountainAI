from ...models.vision_result import VisionResult
from ...models.video_metadata import VideoMetadata

def build_caption_prompt(vision: VisionResult, metadata: VideoMetadata) -> str:
    parts = [f"Buat caption Instagram untuk video di {metadata.location or 'alam'}."]
    if vision.sunrise:
        parts.append("Ada sunrise.")
    if vision.camping:
        parts.append("Ada kegiatan camping.")
    if vision.drone:
        parts.append("Ada shot drone cinematic.")
    if vision.waterfall:
        parts.append("Ada air terjun.")
    parts.append(
        """
Buat caption Instagram.
- Maksimal 150 karakter.
- Gunakan bahasa Indonesia yang santai.
- Tambahkan hook di kalimat pertama.
- Gunakan emoji seperlunya, jangan berlebihan.
- Akhiri dengan CTA.
"""
    )
    return " ".join(parts)
