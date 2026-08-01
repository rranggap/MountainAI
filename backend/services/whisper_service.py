import subprocess
import logging
import tempfile
import time
from pathlib import Path
from typing import Any
from backend.ai.registry.model_registry import ModelRegistry
from backend.core.lifecycle.settings import settings
from backend.models.whisper_result import WhisperResult

logger = logging.getLogger(__name__)

class WhisperService:
    __slots__ = ("model",)

    def __init__(self):
        if not ModelRegistry.has("whisper"):
            raise RuntimeError("Whisper model has not been loaded. Call bootstrap() first.")
        self.model: Any = ModelRegistry.get("whisper")

    def transcribe(self, video_path: str | Path) -> WhisperResult:
        video = Path(video_path)
        if not video.exists():
            raise FileNotFoundError(video)
            
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            audio = Path(tmp.name)
        
        try:
            self._extract_audio(video, audio)
            return self._transcribe(audio)
        finally:
            audio.unlink(missing_ok=True)

    def _extract_audio(self, video: Path, audio: Path):
        root = Path(__file__).resolve().parents[2]
        ffmpeg = root / "ffmpeg" / "bin" / "ffmpeg.exe"
        if not ffmpeg.exists():
            raise FileNotFoundError(f"FFmpeg not found: {ffmpeg}")
            
        logger.info("Extracting audio from %s", video.name)
        command = [str(ffmpeg), "-i", str(video), "-vn", "-acodec", "libmp3lame", "-y", str(audio)]
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=300)
        
        if not audio.exists():
            raise RuntimeError("FFmpeg failed to create audio file.")

    def _transcribe(self, audio: Path) -> WhisperResult:
        logger.info("Running Whisper transcription for %s", audio.name)
        try:
            start = time.perf_counter()
            result = self.model.transcribe(str(audio), language=settings.WHISPER_LANGUAGE)
            elapsed = time.perf_counter() - start
            logger.info("Whisper completed in %.2fs", elapsed)
            
            return WhisperResult(
                text=result["text"],
                language=result.get("language", settings.WHISPER_LANGUAGE),
                duration=result.get("duration", 0.0)
            )
        except Exception:
            logger.exception("Whisper transcription failed")
            raise
