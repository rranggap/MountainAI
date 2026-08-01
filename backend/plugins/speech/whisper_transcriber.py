from ..base import Plugin

class WhisperTranscriber(Plugin):
    def setup(self) -> None:
        # Initialize Whisper model here if needed
        pass

    def shutdown(self) -> None:
        # Clean up Whisper model resources here if needed
        pass

    def get_name(self) -> str:
        return "whisper_transcriber"

    def execute(self, audio_path: str) -> str:
        # Simulasi transkripsi menggunakan Whisper
        return "Ini adalah teks hasil transkripsi otomatis."
