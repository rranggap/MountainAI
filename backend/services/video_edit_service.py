"""AI-powered video editing service using LLM + ffmpeg."""

from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import uuid
from pathlib import Path
from typing import Any

from backend.services.ollama import generate_with_ollama
from backend.exceptions import AIError

logger = logging.getLogger("mountain_ai")

FFMPEG_BIN = os.getenv("FFMPEG_PATH", "ffmpeg/bin/ffmpeg.exe")
FFPROBE_BIN = os.getenv("FFPROBE_PATH", "ffmpeg/bin/ffprobe.exe")
OUTPUT_DIR = Path("outputs/edited")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class VideoEditService:
    """Generates AI editing recommendations and applies them via ffmpeg."""

    # ------------------------------------------------------------------
    # 1) Rekomendasi editing dari hasil analisis
    # ------------------------------------------------------------------
    def get_recommendations(self, analysis: dict[str, Any]) -> dict[str, Any]:
        """Gunakan LLM untuk menghasilkan rekomendasi editing berdasarkan analisis video."""

        prompt = self._build_recommendation_prompt(analysis)
        raw = generate_with_ollama(prompt)
        recommendations = self._parse_recommendations(raw)

        return {
            "recommendations": recommendations,
            "raw_ai_response": raw,
        }

    # ------------------------------------------------------------------
    # 2) Auto-edit video berdasarkan instruksi AI
    # ------------------------------------------------------------------
    def auto_edit(
        self,
        video_path: str,
        analysis: dict[str, Any],
        selected_edits: list[str] | None = None,
    ) -> dict[str, Any]:
        """Jalankan editing otomatis pada video berdasarkan analisis AI.

        Args:
            video_path: Path ke video sumber.
            analysis: Hasil analisis video dari VideoAnalyzerService.
            selected_edits: Daftar jenis edit yang dipilih user. Jika None, AI memilih.

        Returns:
            Dict berisi path output, operasi yang dijalankan, dan rekomendasi.
        """
        path = Path(video_path)
        if not path.is_file():
            raise FileNotFoundError(f"Video tidak ditemukan: {path}")

        # Dapatkan rekomendasi AI
        rec_result = self.get_recommendations(analysis)
        recommendations = rec_result["recommendations"]

        # Filter edit yang dipilih user
        if selected_edits:
            recommendations = [
                r for r in recommendations
                if r.get("type") in selected_edits
            ]

        if not recommendations:
            return {
                "success": False,
                "message": "Tidak ada rekomendasi editing yang bisa diterapkan.",
                "recommendations": rec_result["recommendations"],
                "output_path": None,
                "operations": [],
            }

        # Bangun ffmpeg filter chain dari rekomendasi
        operations, ffmpeg_filters = self._build_ffmpeg_filters(recommendations, analysis)

        # Jalankan ffmpeg
        output_name = f"edited_{uuid.uuid4().hex[:8]}{path.suffix}"
        output_path = OUTPUT_DIR / output_name
        self._run_ffmpeg(str(path), str(output_path), ffmpeg_filters)

        logger.info("Auto-edit selesai: %s -> %s", path.name, output_name)

        return {
            "success": True,
            "message": "Video berhasil di-edit secara otomatis oleh AI.",
            "output_path": str(output_path),
            "output_filename": output_name,
            "operations": operations,
            "recommendations": rec_result["recommendations"],
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _build_recommendation_prompt(self, analysis: dict[str, Any]) -> str:
        metadata = analysis.get("metadata", {})
        vision = analysis.get("vision", {})
        objects = analysis.get("objects", {})
        ocr = analysis.get("ocr", {})
        analysis_data = analysis.get("analysis", {})

        return f"""Kamu adalah AI editor video profesional. Berdasarkan hasil analisis video berikut, berikan rekomendasi editing yang spesifik dan actionable.

METADATA VIDEO:
- Durasi: {metadata.get('duration', 'N/A')} detik
- Resolusi: {metadata.get('width', '?')}x{metadata.get('height', '?')}
- FPS: {metadata.get('fps', '?')}
- Bitrate: {metadata.get('bitrate', 'N/A')}

HASIL ANALISIS VISUAL:
{json.dumps(vision, indent=2, default=str, ensure_ascii=False)[:500]}

OBJEK TERDETEKSI:
{json.dumps(objects, indent=2, default=str, ensure_ascii=False)[:300]}

TEKS OCR:
{json.dumps(ocr, indent=2, default=str, ensure_ascii=False)[:300]}

SKOR & REKOMENDASI SAAT INI:
{json.dumps(analysis_data, indent=2, default=str, ensure_ascii=False)[:400]}

Berikan rekomendasi dalam format JSON array dengan struktur:
[
  {{
    "type": "trim|brightness|contrast|saturation|speed|stabilize|denoise|sharpen|crop|resize",
    "priority": "high|medium|low",
    "reason": "Alasan mengapa edit ini diperlukan",
    "params": {{"key": "value"}},
    "description": "Deskripsi singkat edit"
  }}
]

Berikan 3-7 rekomendasi yang paling berdampak. Hanya respond dengan JSON array, tanpa teks tambahan."""

    def _parse_recommendations(self, raw: str) -> list[dict[str, Any]]:
        """Parse JSON array dari respons LLM."""
        # Cari JSON array dalam respons
        match = re.search(r'\[.*\]', raw, re.DOTALL)
        if not match:
            logger.warning("Gagal parse rekomendasi AI, return fallback")
            return self._fallback_recommendations()

        try:
            data = json.loads(match.group())
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            logger.warning("JSON decode error pada rekomendasi AI")

        return self._fallback_recommendations()

    def _fallback_recommendations(self) -> list[dict[str, Any]]:
        """Rekomendasi default jika AI gagal."""
        return [
            {
                "type": "brightness",
                "priority": "medium",
                "reason": "Optimasi kecerahan untuk visibilitas lebih baik",
                "params": {"value": "0.05"},
                "description": "Sedikit naikkan kecerahan",
            },
            {
                "type": "contrast",
                "priority": "medium",
                "reason": "Tingkatkan kontras untuk tampilan lebih tajam",
                "params": {"value": "1.1"},
                "description": "Tingkatkan kontras 10%",
            },
            {
                "type": "sharpen",
                "priority": "low",
                "reason": "Pertajam detail visual",
                "params": {},
                "description": "Terapkan filter sharpen ringan",
            },
        ]

    def _build_ffmpeg_filters(
        self,
        recommendations: list[dict[str, Any]],
        analysis: dict[str, Any],
    ) -> tuple[list[str], list[str]]:
        """Konversi rekomendasi AI menjadi ffmpeg filter chain."""
        operations: list[str] = []
        filters: list[str] = []

        for rec in recommendations:
            edit_type = rec.get("type", "")
            params = rec.get("params", {})

            if edit_type == "brightness":
                val = float(params.get("value", "0.05"))
                filters.append(f"eq=brightness={val}")
                operations.append(f"Brightness: {val:+.2f}")

            elif edit_type == "contrast":
                val = float(params.get("value", "1.1"))
                filters.append(f"eq=contrast={val}")
                operations.append(f"Contrast: {val:.2f}x")

            elif edit_type == "saturation":
                val = float(params.get("value", "1.2"))
                filters.append(f"eq=saturation={val}")
                operations.append(f"Saturation: {val:.2f}x")

            elif edit_type == "sharpen":
                filters.append("unsharp=5:5:0.8:5:5:0.0")
                operations.append("Sharpen: unsharp mask")

            elif edit_type == "denoise":
                filters.append("hqdn3d=4:3:6:4.5")
                operations.append("Denoise: hqdn3d")

            elif edit_type == "stabilize":
                filters.append("deshake")
                operations.append("Stabilize: deshake")

            elif edit_type == "speed":
                val = float(params.get("value", "1.0"))
                if 0.5 <= val <= 4.0 and val != 1.0:
                    filters.append(f"setpts={1/val}*PTS")
                    operations.append(f"Speed: {val}x")

            elif edit_type == "resize":
                w = params.get("width", "1920")
                h = params.get("height", "1080")
                filters.append(f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2")
                operations.append(f"Resize: {w}x{h}")

            elif edit_type == "crop":
                w = params.get("width", "iw")
                h = params.get("height", "ih")
                x = params.get("x", "(iw-ow)/2")
                y = params.get("y", "(ih-oh)/2")
                filters.append(f"crop={w}:{h}:{x}:{y}")
                operations.append(f"Crop: {w}x{h}")

        return operations, filters

    def _run_ffmpeg(self, input_path: str, output_path: str, filters: list[str]) -> None:
        """Jalankan ffmpeg dengan filter chain."""
        cmd = [FFMPEG_BIN, "-y", "-i", input_path]

        if filters:
            # Gabung semua filter video
            vf = ",".join(filters)
            cmd.extend(["-vf", vf])

        cmd.extend(["-c:a", "copy", output_path])

        logger.info("FFmpeg command: %s", " ".join(cmd))

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,
            )
            if result.returncode != 0:
                logger.error("FFmpeg error: %s", result.stderr[-500:] if result.stderr else "unknown")
                raise AIError(f"FFmpeg gagal (exit code {result.returncode})")
        except subprocess.TimeoutExpired:
            raise AIError("FFmpeg timeout - video terlalu besar atau proses terlalu lama")
        except FileNotFoundError:
            raise AIError(f"FFmpeg tidak ditemukan di: {FFMPEG_BIN}")