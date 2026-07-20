# MountainAI Creator Studio

Platform otomatisasi konten TikTok untuk pegiat gunung. Didukung oleh FastAPI, Streamlit, SQLite, dan Ollama lokal.

## Fitur
- **Content Planner:** Generate ide konten, caption, dan hashtag berbasis AI (Llama3).
- **Local Processing:** Semua pemrosesan AI berjalan lokal di komputer Anda.
- **History Tracking:** Riwayat konten tersimpan di database SQLite.

## Struktur Proyek
- `backend/`: API Server & Logika AI.
- `frontend/`: UI Streamlit.
- `database/`: Penyimpanan data lokal.

## Cara Menjalankan
1. Pastikan Ollama berjalan dengan model `llama3`.
2. Jalankan Backend: `uvicorn backend.main:app --reload`
3. Jalankan Frontend: `streamlit run frontend/app.py`