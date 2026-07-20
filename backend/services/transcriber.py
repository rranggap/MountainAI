import whisper
import os
import subprocess

def extract_audio_and_transcribe(video_path):
    # 1. Menentukan path output audio sementara menggunakan FFmpeg
    audio_output = video_path.replace(".mp4", ".mp3")
    
    # 2. Panggil FFmpeg via kode Python untuk mengekstrak audio dari video secara instan
    command = f"ffmpeg -i {video_path} -vn -acodec libmp3lame -y {audio_output}"
    subprocess.run(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if not os.path.exists(audio_output):
        raise Exception("FFmpeg gagal mengekstrak audio dari video. Pastikan FFmpeg terinstal di sistem Anda.")
        
    try:
        # 3. Muat model Whisper gratis milik OpenAI (versi 'tiny/base' ringan untuk laptop biasa)
        model = whisper.load_model("base")
        
        # 4. Lakukan transkrip suara dengan target deteksi bahasa Indonesia
        result = model.transcribe(audio_output, language="id")
        
        return result["text"]
    finally:
        # Bersihkan file sampah audio .mp3 setelah teks didapatkan
        if os.path.exists(audio_output):
            os.remove(audio_output)