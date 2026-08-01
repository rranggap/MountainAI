"""TrendHunterService — Riset tren konten pendakian & sound viral TikTok via Gemini + Google Search."""

from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Final

from google import genai
from google.genai import types

logger = logging.getLogger("mountain_ai")

_CACHE_TTL: Final[int] = 3600  # 1 jam


def _gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY belum diset di environment.")
    return genai.Client(api_key=api_key)


def _search_grounded_query(client: genai.Client, prompt: str) -> str:
    """Kirim prompt ke Gemini 2.5 Flash dengan Google Search grounding."""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())]
        ),
    )
    return response.text or ""


class TrendHunterService:
    """Service untuk riset tren viral konten pendakian gunung dan sound TikTok."""

    __slots__ = ("_client", "_cache")

    def __init__(self) -> None:
        self._client: genai.Client | None = None
        self._cache: dict[str, tuple[float, Any]] = {}

    @property
    def client(self) -> genai.Client:
        if self._client is None:
            self._client = _gemini_client()
        return self._client

    # ---------- cache helper ----------
    def _get_cached(self, key: str) -> Any | None:
        if key in self._cache:
            ts, data = self._cache[key]
            if time.time() - ts < _CACHE_TTL:
                return data
            del self._cache[key]
        return None

    def _set_cached(self, key: str, data: Any) -> None:
        self._cache[key] = (time.time(), data)

    # ---------- public API ----------

    def get_daily_trends(self) -> dict[str, Any]:
        """Ringkasan harian: sound viral, destinasi populer, gaya konten trending."""
        cached = self._get_cached("daily_trends")
        if cached is not None:
            return cached

        prompt = (
            "Kamu adalah AI riset tren TikTok khusus konten pendakian gunung dan alam bebas di Indonesia.\n"
            "Lakukan riset online terkini dan berikan laporan LENGKAP dalam Bahasa Indonesia.\n\n"
            "Format output HARUS berupa JSON valid dengan struktur berikut:\n"
            "```json\n"
            "{\n"
            '  "tanggal_riset": "YYYY-MM-DD",\n'
            '  "sound_viral": [\n'
            '    {"judul": "...", "artis": "...", "alasan_viral": "...", "cocok_untuk": "..."}\n'
            "  ],\n"
            '  "destinasi_viral": [\n'
            '    {"nama": "...", "lokasi": "...", "alasan_trending": "...", "jumlah_views_estimasi": "..."}\n'
            "  ],\n"
            '  "gaya_konten_trending": [\n'
            '    {"nama_tren": "...", "deskripsi": "...", "contoh_format": "...", "tips_eksekusi": "..."}\n'
            "  ],\n"
            '  "hashtag_populer": ["#...", "#...", "..."],\n'
            '  "rekomendasi_posting": {"waktu_terbaik": "...", "durasi_ideal": "...", "tips_caption": "..."}\n'
            "}\n"
            "```\n\n"
            "Pastikan data berdasarkan tren TERKINI yang sedang viral di TikTok Indonesia."
        )

        raw = _search_grounded_query(self.client, prompt)
        result = self._parse_json_response(raw, "daily_trends")
        self._set_cached("daily_trends", result)
        return result

    def get_viral_sounds(self) -> dict[str, Any]:
        """Cari sound/musik TikTok yang sedang viral untuk konten pendakian."""
        cached = self._get_cached("viral_sounds")
        if cached is not None:
            return cached

        prompt = (
            "Kamu adalah pakar riset musik dan sound TikTok Indonesia.\n"
            "Cari dan analisis sound/musik yang sedang VIRAL di TikTok untuk konten bertema:\n"
            "- Pendakian gunung\n"
            "- Alam bebas & camping\n"
            "- Sunset/sunrise di gunung\n"
            "- Perjalanan hiking\n\n"
            "Format output HARUS berupa JSON valid:\n"
            "```json\n"
            "{\n"
            '  "sound_viral_alam": [\n'
            '    {\n'
            '      "judul_sound": "...",\n'
            '      "artis_creator": "...",\n'
            '      "genre": "...",\n'
            '      "jumlah_video_pakai": "...",\n'
            '      "mood": "...",\n'
            '      "cocok_untuk_scene": "...",\n'
            '      "link_referensi": "..."\n'
            "    }\n"
            "  ],\n"
            '  "sound_trending_umum": [\n'
            '    {\n'
            '      "judul_sound": "...",\n'
            '      "artis_creator": "...",\n'
            '      "bisa_dipakai_konten_alam": true,\n'
            '      "saran_penggunaan": "..."\n'
            "    }\n"
            "  ],\n"
            '  "tips_memilih_sound": "..."\n'
            "}\n"
            "```\n\n"
            "Berikan minimal 5 sound viral untuk tiap kategori. Data harus terkini."
        )

        raw = _search_grounded_query(self.client, prompt)
        result = self._parse_json_response(raw, "viral_sounds")
        self._set_cached("viral_sounds", result)
        return result

    def get_viral_hiking_content(self) -> dict[str, Any]:
        """Cari referensi konten pendakian yang sedang viral di TikTok/Instagram."""
        cached = self._get_cached("viral_hiking")
        if cached is not None:
            return cached

        prompt = (
            "Kamu adalah content strategist profesional untuk niche pendakian gunung di Indonesia.\n"
            "Lakukan riset TERKINI tentang konten pendakian yang sedang VIRAL di TikTok dan Instagram.\n\n"
            "Format output HARUS berupa JSON valid:\n"
            "```json\n"
            "{\n"
            '  "konten_viral": [\n'
            '    {\n'
            '      "judul_konten": "...",\n'
            '      "creator": "...",\n'
            '      "platform": "TikTok/Instagram",\n'
            '      "estimasi_views": "...",\n'
            '      "format_video": "...",\n'
            '      "durasi": "...",\n'
            '      "elemen_kunci": ["...", "..."],\n'
            '      "kenapa_viral": "...",\n'
            '      "bisa_ditiru": true,\n'
            '      "cara_adaptasi": "..."\n'
            "    }\n"
            "  ],\n"
            '  "gunung_trending": [\n'
            '    {\n'
            '      "nama_gunung": "...",\n'
            '      "lokasi": "...",\n'
            '      "alasan_trending": "...",\n'
            '      "spot_konten_terbaik": ["...", "..."],\n'
            '      "hashtag_terkait": ["...", "..."]\n'
            "    }\n"
            "  ],\n"
            '  "ide_konten_rekomendasi": [\n'
            '    {\n'
            '      "ide": "...",\n'
            '      "format": "...",\n'
            '      "durasi_ideal": "...",\n'
            '      "sound_rekomendasi": "...",\n'
            '      "hook_pembuka": "...",\n'
            '      "hashtag": ["...", "..."]\n'
            "    }\n"
            "  ]\n"
            "}\n"
            "```\n\n"
            "Berikan minimal 5 konten viral dan 3 gunung trending. Data harus real dan terkini."
        )

        raw = _search_grounded_query(self.client, prompt)
        result = self._parse_json_response(raw, "viral_hiking")
        self._set_cached("viral_hiking", result)
        return result

    def get_content_strategy(self, topic: str = "pendakian gunung") -> dict[str, Any]:
        """Buat strategi konten AI berdasarkan tren terkini."""
        cache_key = f"strategy_{topic}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        prompt = (
            f"Kamu adalah AI content strategist untuk kreator TikTok bertema '{topic}' di Indonesia.\n"
            "Berdasarkan tren TERKINI, buatkan strategi konten lengkap.\n\n"
            "Format output HARUS berupa JSON valid:\n"
            "```json\n"
            "{\n"
            f'  "topik": "{topic}",\n'
            '  "analisis_tren": "...",\n'
            '  "strategi_7_hari": [\n'
            '    {\n'
            '      "hari": 1,\n'
            '      "jenis_konten": "...",\n'
            '      "judul": "...",\n'
            '      "hook": "...",\n'
            '      "sound_rekomendasi": "...",\n'
            '      "hashtag": ["...", "..."],\n'
            '      "waktu_posting": "...",\n'
            '      "durasi": "...",\n'
            '      "tips_editing": "..."\n'
            "    }\n"
            "  ],\n"
            '  "tips_grow_akun": ["...", "..."],\n'
            '  "kesalahan_umum": ["...", "..."]\n'
            "}\n"
            "```\n\n"
            "Buat strategi untuk 7 hari ke depan. Semua rekomendasi harus actionable dan spesifik."
        )

        raw = _search_grounded_query(self.client, prompt)
        result = self._parse_json_response(raw, cache_key)
        self._set_cached(cache_key, result)
        return result

    # ---------- internal ----------

    @staticmethod
    def _parse_json_response(raw: str, label: str) -> dict[str, Any]:
        """Coba parse JSON dari respons Gemini. Fallback ke raw text."""
        # Coba ekstrak JSON dari code block
        cleaned = raw.strip()
        if "```json" in cleaned:
            start = cleaned.index("```json") + 7
            end = cleaned.index("```", start)
            cleaned = cleaned[start:end].strip()
        elif "```" in cleaned:
            start = cleaned.index("```") + 3
            end = cleaned.index("```", start)
            cleaned = cleaned[start:end].strip()

        try:
            return json.loads(cleaned)
        except (json.JSONDecodeError, ValueError):
            logger.warning("Gagal parse JSON untuk %s, return raw text", label)
            return {"raw_response": raw, "parse_error": True}