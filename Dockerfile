# ==========================================
# Tahap 1: Builder (Kompilasi dependensi)
# ==========================================
FROM python:3.10-slim AS builder

WORKDIR /app

# Install dependensi sistem yang dibutuhkan untuk kompilasi (misal: untuk psycopg2 atau uvicorn)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Buat virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install dependencies
COPY requirements.txt .
# Catatan: Pastikan torch diinstal dengan dukungan CUDA di requirements.txt
# Contoh: --extra-index-url https://download.pytorch.org/whl/cu118
RUN pip install --no-cache-dir -U pip setuptools \
    && pip install --no-cache-dir -r requirements.txt

# ==========================================
# Tahap 2: Runner (Image produksi yang ringan)
# ==========================================
FROM python:3.10-slim

WORKDIR /app

# Install libGL untuk OpenCV (YOLO) dan ffmpeg (Whisper)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libglib2.0-0 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Salin virtual environment dari tahap builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Buat user non-root demi keamanan
RUN useradd -m -s /bin/bash appuser

# Buat direktori yang dibutuhkan dan berikan akses ke appuser
RUN mkdir -p /app/database /app/temp/uploads \
    && chown -R appuser:appuser /app

# Salin seluruh kode aplikasi (kecuali yang ada di .dockerignore)
COPY --chown=appuser:appuser . .

# Gunakan user non-root
USER appuser

# Port default FastAPI
EXPOSE 8000

# Perintah default (bisa di-override oleh docker-compose)
CMD ["uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000"]