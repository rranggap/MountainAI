# MountainAI Studio

MountainAI Studio adalah sistem operasi untuk kreator konten berbasis AI.

## Fitur Utama
- **Modular Plugin System**: Tambahkan fitur baru tanpa mengubah core.
- **AI-Powered Analysis**: Analisis video otomatis dengan dukungan berbagai model AI.
- **Background Processing**: Analisis video berjalan di latar belakang.
- **Caching System**: Hasil analisis tersimpan untuk performa lebih cepat.

## Struktur Proyek
```
MountainAI/
├── backend/
├── frontend/
├── docs/
├── tests/
├── plugins/
├── docker/
├── .github/
└── README.md
```

## Instalasi
1. Clone repository: `git clone https://github.com/rranggap/MountainAI.git`
2. Install dependencies: `pip install -r requirements.txt`
3. Jalankan aplikasi: `python backend/main.py`

## Menjalankan Test
`pytest tests/`

## Menjalankan Docker
`docker-compose -f docker/docker-compose.yml up`

## Roadmap
Lihat [ROADMAP.md](ROADMAP.md) untuk detail pengembangan.