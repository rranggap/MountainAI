"""AI-powered mountain guide service using LLM."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from backend.services.ollama import generate_with_ollama
from backend.exceptions import AIError

logger = logging.getLogger("mountain_ai")


class MountainGuideService:
    """Generates complete climbing & travel guide for mountains and hills worldwide."""

    def generate_guide(
        self,
        mountain_name: str,
        current_location: str,
        transport_preference: str = "Campuran",
    ) -> dict[str, Any]:
        """Gunakan LLM untuk menghasilkan panduan lengkap pendakian gunung atau bukit.

        Args:
            mountain_name: Nama gunung atau bukit tujuan.
            current_location: Lokasi keberangkatan user.
            transport_preference: Preferensi kendaraan (Darat, Udara, Campuran).

        Returns:
            Dict terstruktur berisi info transportasi, biaya, akomodasi, persiapan fisik/mental.
        """
        prompt = self._build_guide_prompt(
            mountain_name, current_location, transport_preference
        )
        try:
            raw = generate_with_ollama(prompt)
            data = self._parse_response(raw)
            return data
        except Exception as exc:
            logger.exception("Gagal menghasilkan panduan gunung/bukit")
            raise AIError(f"Gagal generate panduan gunung/bukit: {exc}") from exc

    def _build_guide_prompt(
        self,
        mountain_name: str,
        current_location: str,
        transport_preference: str,
    ) -> str:
        return f"""Kamu adalah asisten ahli pendakian gunung/bukit dan travel planner internasional.
Berikan panduan perjalanan dan pendakian yang sangat lengkap, akurat, dan realistis untuk tujuan berikut (bisa berupa gunung atau bukit di seluruh dunia):

GUNUNG/BUKIT TUJUAN: {mountain_name}
LOKASI KEBERANGKATAN: {current_location}
PREFERENSI TRANSPORTASI: {transport_preference}

Berikan informasi detail untuk seluruh kategori berikut:
1. Informasi Dasar (ketinggian mdpl/kaki, lokasi negara/provinsi, tingkat kesulitan trek/medan, waktu terbaik berkunjung).
2. Transportasi & Rute Perjalanan (opsi kendaraan, estimasi durasi dalam jam, rute jalan/penerbangan, estimasi total biaya transportasi).
3. Izin & Biaya Registrasi (prosedur perizinan/SIMAKSI/tiket masuk, kisaran biaya registrasi/tiket masuk bagi turis domestik/asing).
4. Akomodasi & Logistik Basecamp/Titik Awal (rekomendasi penginapan terdekat, ketersediaan makanan & air di sekitar basecamp/titik awal).
5. Persiapan Fisik & Mental (jadwal latihan fisik spesifik untuk medan ini, persiapan mental menghadapi tantangan cuaca/medan, daftar perlengkapan wajib).
6. Perkiraan Total Anggaran Kasar (akumulasi seluruh biaya dasar dalam IDR atau mata uang lokal terkait).

Format output HARUS berupa JSON valid dengan struktur kunci berikut:
{{
  "basic_info": {{
    "altitude": "ketinggian dalam mdpl / kaki",
    "location": "lokasi administratif gunung/bukit",
    "difficulty": "mudah/sedang/sulit/ekstrem beserta penjelasan singkat",
    "best_time": "bulan terbaik untuk mendaki/berkunjung"
  }},
  "transportation": {{
    "options": [
      {{
        "mode": "nama moda transportasi (misal: Pesawat + Kereta)",
        "route": "deskripsi rute singkat",
        "duration": "estimasi durasi (misal: 12 jam)",
        "estimated_cost": "estimasi biaya (misal: Rp 1.500.000)"
      }}
    ],
    "recommendation": "rekomendasi transportasi terbaik"
  }},
  "registration": {{
    "procedure": "cara registrasi/simaksi",
    "cost": "rincian biaya tiket/izin masuk"
  }},
  "basecamp_facilities": {{
    "lodging": "pilihan tempat menginap/basecamp",
    "food_water": "informasi warung makan, logistik, dan ketersediaan air"
  }},
  "preparation": {{
    "physical": "latihan fisik yang direkomendasikan",
    "mental": "persiapan mental/tantangan khusus",
    "essential_gear": ["perlengkapan 1", "perlengkapan 2"]
  }},
  "budget_estimation": {{
    "total": "total estimasi biaya keseluruhan",
    "notes": "catatan anggaran tambahan jika ada"
  }}
}}

PENTING: Hanya jawab dengan JSON valid. Jangan berikan teks pembuka atau penutup."""

    def _parse_response(self, raw: str) -> dict[str, Any]:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            raise AIError("Response dari AI tidak mengandung format JSON yang valid.")

        try:
            return json.loads(match.group())
        except json.JSONDecodeError as e:
            logger.warning("Gagal parsing JSON panduan gunung: %s", raw)
            raise AIError(f"Format JSON rusak: {e}") from e