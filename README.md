# 🏔️ MountainAI - Enterprise Multimodal AI Backend

![CI/CD Pipeline](https://github.com/rranggap/MountainAI/actions/workflows/ci.yml/badge.svg)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)
![Celery](https://img.shields.io/badge/Celery-Distributed_Task-37814A.svg)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)

MountainAI adalah arsitektur *backend* berkinerja tinggi (High-Concurrency) untuk pemrosesan AI multimodal asinkron. Sistem ini dirancang untuk menangani analisis video berat menggunakan kombinasi **YOLO (Computer Vision)** dan **Whisper (Speech-to-Text)** tanpa memblokir lalu lintas API utama.

## ✨ Fitur Utama

- **Arsitektur Asinkron:** Dibangun di atas **FastAPI** dan antrean pesan terdistribusi **Celery** + **Redis**.
- **Object Storage (S3-Compatible):** Terintegrasi penuh dengan **MinIO** untuk penanganan *file* raksasa yang 100% *stateless*.
- **Pembersihan Resource Otomatis:** Menggunakan `AICustomTask` (Callback Base) untuk mencegah *Memory/VRAM Leak* dan *disk full*.
- **Keamanan Lapis Baja:** Dilindungi oleh autentikasi **OAuth2/JWT** dan *Reverse Proxy* **NGINX** dengan pembatasan ukuran *request*.
- **Observabilitas:** Melacak setiap *request* lintas-layanan menggunakan `X-Correlation-ID`.
- **CI/CD Ready:** Otomatisasi pengujian dan perakitan Docker melalui **GitHub Actions**.

## 🏗️ Arsitektur Sistem

1. **Client** -> Mengirim video via HTTP POST ke **NGINX**.
2. **NGINX** -> Meneruskan ke **FastAPI** (Verifikasi JWT Auth).
3. **FastAPI** -> Mengunggah video ke **MinIO (S3)** dan mendaftarkan *task* ke **Redis Broker**.
4. **Celery Workers** -> Menarik *task*, mengunduh video dari S3, mengeksekusi YOLO & Whisper secara paralel (*Celery Chord*).
5. **Cleanup Task** -> Menghapus *file* S3 & *cache* sementara setelah inferensi selesai.

## 🚀 Prasyarat Sistem

- **Docker** & **Docker Compose** v2+
- RAM minimal 8 GB (16 GB sangat direkomendasikan untuk AI Inference).
- *NVIDIA GPU dengan dukungan CUDA (Opsional, direkomendasikan untuk performa optimal).*

## 🛠️ Instalasi & Menjalankan Aplikasi (Quick Start)

1. **Kloning Repositori:**
   ```bash
   git clone https://github.com/rranggap/MountainAI.git
   cd MountainAI
   ```
2. **Siapkan Environment Variables:**
   Salin file contoh ke `.env` lokal Anda:
   ```bash
   cp .env.example .env
   ```
   *(Pastikan untuk mengisi kredensial MinIO, JWT Secret, dan URL Database di dalam `.env`)*.

3. **Jalankan dengan Docker Compose:**
   ```bash
   docker compose up -d --build
   ```
4. **Akses Layanan:**
   - **FastAPI Swagger UI:** http://localhost:8000/docs
   - **MinIO Console:** http://localhost:9001 (Default login: `minioadmin` / `minioadmin`)

## 🧪 Pengujian (Testing)

Proyek ini dilengkapi dengan unit testing menggunakan `pytest`. Pengujian berjalan otomatis di GitHub Actions setiap ada push.

Untuk menjalankan pengujian secara lokal:
```bash
# 1. Aktifkan virtual environment Anda (jika ada)
# 2. Instal dependensi testing
pip install -r requirements-test.txt

# 3. Jalankan pytest
python -m pytest -v
```

## 🔐 Ringkasan Endpoint API

| Method | Endpoint                      | Deskripsi                               | Auth Required |
|--------|-------------------------------|-----------------------------------------|:-------------:|
| POST   | /api/v1/auth/register         | Mendaftarkan pengguna baru              |       ❌       |
| POST   | /api/v1/auth/login            | Mendapatkan JWT (Oauth2)                |       ❌       |
| POST   | /api/v1/analysis/video        | Mengirim video untuk diproses YOLO/Whisper |       ✅       |

## 📜 Lisensi

Dikembangkan secara internal untuk MountainAI.

*(Catatan: Jangan lupa ubah `<USERNAME_GITHUB_ANDA>` pada baris tautan *badge* CI/CD dan perintah *clone* Git dengan *username* GitHub Anda yang sebenarnya).*