from google import genai
from google.genai import types
import time
import os


def analyze_video(api_key: str, video_path: str) -> str:
    client = genai.Client(api_key=api_key)

    uploaded = client.files.upload(
        path=video_path,
        config=types.UploadFileConfig(mime_type="video/mp4"),
    )

    # Wait until file is processed
    while uploaded.state.name == "PROCESSING":
        time.sleep(3)
        uploaded = client.files.get(name=uploaded.name)

    if uploaded.state.name == "FAILED":
        raise ValueError(f"File upload failed: {uploaded.state.name}")

    prompt = (
        "Analisis video pendakian ini dengan teliti. Deteksi kemunculan elemen alam berikut: "
        "Pemandangan/Landscape, Sunrise/Sunset, Awan/Samudra Awan, Camping/Tenda, dan Air Terjun. "
        "Kamu WAJIB menjawab dan memberikan ulasan dalam Bahasa Indonesia yang kasual namun informatif. "
        "Berikan output dengan struktur berikut:\n"
        "1. Menit atau detik kemunculan tiap elemen alam yang terdeteksi.\n"
        "2. Beri skor keindahan (1-10) untuk bagian video yang paling cocok dijadikan HOOK awal video TikTok beserta alasannya."
    )

    response = client.models.generate_content(
        model="gemini-1.5-pro",
        contents=[uploaded, prompt],
    )
    return response.text
