import os
from dotenv import load_dotenv

load_dotenv()

# Konfigurasi Direktori - points to parent backend dir
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# Pastikan folder esensial otomatis terbuat jika belum ada
for folder in [UPLOAD_DIR, OUTPUT_DIR]:
    os.makedirs(folder, exist_ok=True)

# API Key dari Environment Variable atau file .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")