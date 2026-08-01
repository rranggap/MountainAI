import os
import subprocess
from backend.ai.registry.model_registry import ModelRegistry

def extract_audio_and_transcribe(video_path):
    # 1. Menentukan path output audio sementara menggunakan FFmpeg
    audio_output = video_path.replace(".mp4", ".mp3")
    
    # 2. Panggil FFmpeg via kode Python untuk mengekstrak audio dari video secara instan
    # Menggunakan path relatif ke folder ffmpeg di dalam proyek Anda
    ffmpeg_path = os.path.join(os.getcwd(), "ffmpeg", "bin", "ffmpeg.exe")
    
    # Memanggil FFmpeg lokal dengan tanda kutip ganda agar aman dari spasi nama folder
    command = f'"{ffmpeg_path}" -i "{video_path}" -vn -acodec libmp3lame -y "{audio_output}"'
    subprocess.run(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    
    if not os.path.exists(audio_output):
        raise Exception("FFmpeg gagal mengekstrak audio dari video. Pastikan FFmpeg terinstal di sistem Anda.")
        
    try:
        if not ModelRegistry.has("whisper"):
            raise RuntimeError(
                "Whisper model has not been loaded. Call bootstrap() first."
            )
        model = ModelRegistry.get("whisper")
        
        # 4. Lakukan transkrip suara dengan target deteksi bahasa Indonesia
        result = model.transcribe(audio_output, language="id")
        
        return result["text"]
    finally:
        # Bersihkan file sampah audio .mp3 setelah teks didapatkan
        if os.path.exists(audio_output):
            os.remove(audio_output)
