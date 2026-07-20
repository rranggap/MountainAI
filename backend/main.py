from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from pydantic import BaseModel
import requests
import sqlite3
import shutil
import os
from backend.services.transcriber import extract_audio_and_transcribe

app = FastAPI(title="MountainAI Core API")

def get_db():
    conn = sqlite3.connect("mountain_ai.db")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

OLLAMA_URL = "http://localhost:11434/api/generate"

class ContentRequest(BaseModel):
    gunung: str
    fokus: str
    gaya: str

@app.get("/")
def home():
    return {"status": "MountainAI Backend Aktif"}

@app.post("/api/planner")
def generate_content_planner(req: ContentRequest, db: sqlite3.Connection = Depends(get_db)):
    # Menyusun prompt bahasa Indonesia untuk Ollama lokal
    prompt = (
        f"Buatkan paket lengkap konten TikTok mengenai gunung {req.gunung} berfokus pada {req.fokus} dengan gaya bahasa {req.gaya}. "
        "Kamu WAJIB menggunakan Bahasa Indonesia yang santai ala anak gunung (muncak, simaksi, tektok, bonusan).\n"
        "Format output harus rapi menggunakan poin-poin berikut:\n"
        "1. 3 Pilihan Judul & Hook 3 Detik Pertama.\n"
        "2. Caption TikTok Menarik + Ajakan Interaksi.\n"
        "3. Kombinasi 7 Hashtag Potensial FYP.\n"
        "4. Draf Teks Subtitle / Voice Over (< 60 detik)."
    )
    
    try:
        # Memanggil Ollama lokal yang berjalan di komputer Anda
        response = requests.post(OLLAMA_URL, json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        })
        result_data = response.json()
        content = result_data.get("response", "Gagal memproses.")
        
        # Simpan ke SQLite
        db.execute("INSERT INTO history (gunung, fokus, gaya, result) VALUES (?, ?, ?, ?)", 
                   (req.gunung, req.fokus, req.gaya, content))
        db.commit()
        
        return {"result": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Koneksi ke Ollama gagal: {e}")

@app.post("/api/transcribe")
def transcribe_video_subtitles(file: UploadFile = File(...)):
    # Simpan file kiriman user ke folder uploads
    temp_video_path = os.path.join("uploads", file.filename)
    os.makedirs("uploads", exist_ok=True)
    
    with open(temp_video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # Jalankan modul transcriber berbasis Whisper & FFmpeg
        teks_subtitle = extract_audio_and_transcribe(temp_video_path)
        return {"status": "sukses", "subtitle": teks_subtitle}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_video_path):
            os.remove(temp_video_path)
