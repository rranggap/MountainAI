"""Orchestrator service that composes video analysis from sub-services."""

from __future__ import annotations

import json
import logging
import os
import re
import tempfile
from pathlib import Path
from typing import Any

import cv2

from backend.services.ollama import generate_with_ollama
from backend.services.video.metadata_extractor import MetadataExtractor
from backend.services.video.frame_extractor import FrameExtractor
from backend.services.vision.vision_service import VisionService
from backend.services.vision.yolo_service import YOLOService
from backend.services.ocr_service import OCRService
from backend.services.vision.score_calculator import ScoreCalculator

logger = logging.getLogger("mountain_ai")


class VideoAnalyzerService:
    """High-level facade that runs the full video analysis pipeline.

    Returns a dict with keys expected by the ``/video/analyze`` endpoint:
    ``metadata``, ``vision``, ``analysis``, ``objects``, ``frames``, ``ocr``.
    """

    def __init__(self) -> None:
        self._metadata_extractor = MetadataExtractor()
        self._frame_extractor = FrameExtractor()
        self._yolo = YOLOService()
        self._vision = VisionService()
        self._ocr = OCRService()
        self._scorer = ScoreCalculator(self._vision.config)

    # ------------------------------------------------------------------
    def analyze(self, video_path: str) -> dict[str, Any]:
        """Run full pipeline on *video_path* and return combined result dict."""
        path = Path(video_path)
        if not path.is_file():
            raise FileNotFoundError(f"Video file not found: {path}")

        logger.info("Starting video analysis pipeline for %s", path.name)

        # 1. Metadata
        metadata = self._metadata_extractor.extract(path)
        w, h = metadata.width or 0, metadata.height or 0
        
        if h >= 2160: res_label = "4K (2160p)"
        elif h >= 1080: res_label = "FHD (1080p)"
        elif h >= 720: res_label = "HD (720p)"
        elif h >= 480: res_label = "SD (480p)"
        else: res_label = f"{w}x{h}"

        # Format file size
        size_mb = metadata.file_size / (1024 * 1024)
        if size_mb >= 1024:
            size_str = f"{size_mb / 1024:.0f} GB"
        else:
            size_str = f"{int(size_mb)} MB"

        metadata_dict = {
            "duration": metadata.duration,
            "fps": metadata.fps,
            "resolution": f"{res_label} ({w}x{h})",
            "file_size": size_str
        }

        # 2. Object detection (YOLO)
        yolo_result = self._yolo.detect(path)
        objects_dict: dict[str, Any] = {
            "summary": {
                name: {
                    "max_count": s.count,
                    "avg_confidence": s.avg_confidence,
                }
                for name, s in yolo_result.summary.items()
            }
        }

        # 3. Vision analysis (needs objects summary)
        vision_result = self._vision.analyze(str(path), objects_dict)

        # 4. Extract key frames and save as temp images for OCR
        frame_paths: list[Path] = []
        tmp_dir = Path(tempfile.mkdtemp(prefix="mtn_frames_"))
        try:
            fps = metadata.fps or 30.0
            interval = max(1, int(fps))  # ~1 frame per second
            for idx, frame in enumerate(
                self._frame_extractor.extract_frames(path, interval=interval)
            ):
                frame_file = tmp_dir / f"frame_{idx:04d}.jpg"
                cv2.imwrite(str(frame_file), frame)
                frame_paths.append(frame_file)

            # 5. OCR on extracted frames
            ocr_result = self._ocr.detect(frame_paths)
        finally:
            # Cleanup temp frames
            for fp in frame_paths:
                fp.unlink(missing_ok=True)
            if tmp_dir.exists():
                try:
                    tmp_dir.rmdir()
                except OSError:
                    pass

        # 6. Build analysis summary using AI via Ollama
        prompt = f"""Kamu adalah AI analis konten video pendakian gunung profesional. Analisis video berikut berdasarkan data ekstraksi komputer vision dan metadata.
 
METADATA VIDEO:
- Durasi: {metadata_dict['duration']} detik
- Resolusi: {metadata_dict['resolution']}
- FPS: {metadata_dict['fps']}
- Ukuran: {metadata_dict['file_size']}

OBJEK TERDETEKSI (YOLO):
{json.dumps(objects_dict.get("summary", {}), indent=2, ensure_ascii=False)}

TEKS TERDETEKSI (OCR):
{json.dumps(ocr_result.summary if hasattr(ocr_result, 'summary') else ocr_result.get('summary', []), indent=2, ensure_ascii=False)}

METRIKS VISUAL:
{json.dumps(vision_result.model_dump() if hasattr(vision_result, 'model_dump') else getattr(vision_result, '__dict__', {}), indent=2, ensure_ascii=False)}

Tugas Anda adalah menghasilkan analisis performa konten dalam format JSON dengan kunci berikut:
- "hook_score": (integer 0-100)
- "fyp_score": (integer 0-100)
- "caption": (string, caption media sosial yang menarik dan kreatif dalam Bahasa Indonesia menggunakan emoji, relevan dengan pendakian)
- "hook_analysis_2_3s": (string, analisis performa video pada 2-3 detik pertama. Apakah menarik perhatian? Apa yang ditampilkan?)
- "visual_appeal": (string, analisis daya tarik visual video berdasarkan warna, kecerahan, stabilitas, objek, dan estetika pendakian)
- "trimming_recommendation": (string, rekomendasi bagian mana yang harus dipotong atau disunting untuk meningkatkan retensi penonton)
- "recommendations": (array of strings, daftar rekomendasi perbaikan spesifik lainnya)

Format output harus berupa JSON murni tanpa markdown, tanpa penjelasan di awal/akhir.
"""

        hook_score = 0
        fyp_score = 0
        caption = ""
        hook_analysis_2_3s = "Analisis belum tersedia."
        visual_appeal = "Analisis belum tersedia."
        trimming_recommendation = "Analisis belum tersedia."
        ai_recs = []

        try:
            raw_ai = generate_with_ollama(prompt)
            match = re.search(r'\{.*\}', raw_ai, re.DOTALL)
            if match:
                ai_data = json.loads(match.group())
                hook_score = ai_data.get("hook_score", hook_score)
                fyp_score = ai_data.get("fyp_score", fyp_score)
                caption = ai_data.get("caption", caption)
                hook_analysis_2_3s = ai_data.get("hook_analysis_2_3s", hook_analysis_2_3s)
                visual_appeal = ai_data.get("visual_appeal", visual_appeal)
                trimming_recommendation = ai_data.get("trimming_recommendation", trimming_recommendation)
                if "recommendations" in ai_data and isinstance(ai_data["recommendations"], list):
                    ai_recs = ai_data["recommendations"]
            else:
                raise ValueError("Invalid JSON from Ollama")
        except Exception as e:
            logger.error("Ollama failed, falling back to heuristic scoring: %s", e)
            # Fallback: calculate scores based on vision metrics
            metrics_arr = vision_result.metrics.model_dump()
            # ScoreCalculator expects float values 0.0-1.0
            confs = {
                "quality": min(max(metrics_arr.get("blur", 0.0) / 100.0, 0.0), 1.0),
                "motion": min(max(metrics_arr.get("motion", 0.0) / 100.0, 0.0), 1.0),
                "lighting": min(max(metrics_arr.get("brightness", 0.0) / 255.0, 0.0), 1.0),
                "scene": min(max(metrics_arr.get("scene_score", 0.0), 0.0), 1.0),
                "visual": min(max(metrics_arr.get("saturation", 0.0) / 255.0, 0.0), 1.0),
                "fyp": min(max(metrics_arr.get("scene_score", 0.0), 0.0), 1.0),
                "hook": min(max(metrics_arr.get("motion", 0.0) / 100.0, 0.0), 1.0)
            }
            score = self._scorer.calculate_final_score(confs)
            hook_score = int(confs["hook"] * 100)
            fyp_score = int(confs["fyp"] * 100)

        # Merge vision_result recommendations with AI recommendations
        base_recs = getattr(vision_result, "recommendations", [])
        if not isinstance(base_recs, list):
            base_recs = []
        
        # Add actionable advice based on scores
        if hook_score < 70:
            hook_analysis_2_3s = "Hook kurang kuat. " + hook_analysis_2_3s
            base_recs.extend([
                "Gunakan teknik 'pattern interrupt' di 3 detik pertama.",
                "Tambahkan teks hook yang kontras dan provokatif.",
                "Gunakan transisi cepat untuk menjaga atensi.",
                "Pastikan audio pembuka memiliki impact tinggi.",
                "Gunakan close-up shot yang emosional di awal.",
                "Hindari intro yang terlalu lambat atau membosankan.",
                "Tampilkan hasil akhir atau puncak aksi di awal video.",
                "Gunakan musik yang sedang trending untuk meningkatkan engagement.",
                "Pastikan pencahayaan di awal video sangat terang dan jelas.",
                "Gunakan teknik storytelling yang langsung ke inti masalah."
            ])
        if fyp_score < 70:
            visual_appeal = "Visual perlu ditingkatkan. " + visual_appeal
            trimming_recommendation = "Pangkas bagian yang tidak relevan. " + trimming_recommendation
            base_recs.extend([
                "Perpendek durasi video agar lebih padat dan informatif.",
                "Gunakan caption yang mengandung kata kunci pencarian (SEO).",
                "Tambahkan elemen interaktif seperti pertanyaan di akhir video.",
                "Gunakan color grading yang lebih sinematik dan konsisten.",
                "Pastikan pacing video mengikuti irama musik yang digunakan.",
                "Tambahkan subtitle agar video tetap menarik meski tanpa suara.",
                "Gunakan teknik storytelling yang memiliki alur awal, tengah, dan akhir.",
                "Tingkatkan kualitas audio dengan menghilangkan noise latar belakang.",
                "Gunakan sudut pengambilan gambar yang lebih variatif (POV, wide, close-up).",
                "Pastikan video memiliki pesan moral atau nilai edukasi yang jelas."
            ])

        # Merge unique recommendations
        for r in ai_recs:
            if r not in base_recs:
                base_recs.append(r)

        analysis: dict[str, Any] = {
            "score": getattr(vision_result, "score", None),
            "hook_score": hook_score,
            "fyp_score": fyp_score,
            "caption": caption,
            "hook_analysis_2_3s": hook_analysis_2_3s,
            "visual_appeal": visual_appeal,
            "trimming_recommendation": trimming_recommendation,
            "recommendations": base_recs,
            "ai_analysis": {
                "hook_analysis": hook_analysis_2_3s,
                "visual_analysis": visual_appeal,
                "trimming_analysis": trimming_recommendation,
                "generated_at": "AI-Analysis-Engine"
            }
        }

        logger.info("Video analysis pipeline completed for %s", path.name)

        return {
            "metadata": metadata.model_dump() if hasattr(metadata, "model_dump") else metadata.__dict__,
            "vision": vision_result.model_dump() if hasattr(vision_result, "model_dump") else vision_result.__dict__,
            "analysis": analysis,
            "objects": objects_dict,
            "frames": [str(p) for p in frame_paths],
            "ocr": ocr_result.model_dump() if hasattr(ocr_result, "model_dump") else ocr_result.__dict__,
            "recommendation": {"recommendations": base_recs},
        }
