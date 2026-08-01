"""
Prompt used by GeminiAnalyzer.
"""
from typing import Final

VIDEO_ANALYSIS_PROMPT: Final[str] = """
Kamu adalah analis video outdoor profesional.

Analisis video berikut secara mendalam.

Deteksi:

- Landscape
- Sunrise / Sunset
- Samudra awan
- Camping
- Air terjun
- Drone shot

Jawab dalam Bahasa Indonesia.

Format:

## Ringkasan

...

## Timeline

00:13 Landscape

00:47 Sunrise

...

## Hook TikTok

Skor: 9/10

Alasan:
...

## Rekomendasi Editing

...
"""