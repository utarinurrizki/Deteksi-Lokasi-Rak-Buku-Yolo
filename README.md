# Deteksi Lokasi Buku Perpustakaan (YOLO)

Starter project untuk skripsi:
- Flask + Tailwind untuk UI.
- MySQL untuk data buku/rak/kamera.
- OpenCV + YOLO untuk deteksi rak berbasis kamera/CCTV.

## Setup cepat

1. Buat virtual environment dan install dependency:
   - `python -m venv .venv`
   - `.venv\Scripts\activate`
   - `pip install -r requirements.txt`
2. Salin `.env.example` menjadi `.env`, lalu sesuaikan koneksi MySQL.
3. Jalankan setup database otomatis:
   - `python scripts/setup_database.py`
4. Pastikan model tersedia di `weights/best.pt` (atau ubah `YOLO_MODEL_PATH`).
5. Jalankan aplikasi:
   - `python main.py`

## Cara testing sistem

### 1) Smoke test database saja
- `python scripts/test_system.py --skip-http`

### 2) Smoke test database + endpoint
1. Jalankan aplikasi:
   - `python main.py`
2. Di terminal lain jalankan:
   - `python scripts/test_system.py`

Jika server tidak memakai host default, gunakan:
- `python scripts/test_system.py --base-url http://127.0.0.1:5000`

## Cara training model YOLO

Sebelum training, pastikan dataset sudah siap:
- `dataset/images/train`
- `dataset/images/val`
- `dataset/labels/train`
- `dataset/labels/val`
- `dataset/data.yaml`

### Training standar (awal)
- `python scripts/train_yolo.py`
-  python scripts/train_yolo.py --model dataset/yolov8n.pt
-  python -m ultralytics yolo detect train resume model=runs/train/rak_detector/weights/last.pt

### Training dengan parameter kustom
- `python scripts/train_yolo.py --data dataset/data.yaml --model yolov8n.pt --epochs 100 --imgsz 640 --batch 16 --device 0 --name eksperimen_1`

Hasil training akan muncul di folder `runs/train/<name>`.
File model terbaik biasanya berada di:
- `runs/train/<name>/weights/best.pt`

Setelah training selesai:
1. Salin `best.pt` ke folder `weights/` atau ubah `YOLO_MODEL_PATH` di `.env`.
2. Jalankan ulang aplikasi dan uji deteksi.

## Endpoint utama

- `GET /` -> halaman pencarian buku
- `GET /books/<id_buku>` -> detail buku + lokasi rak
- `GET /detect/live?book_id=<id>` -> halaman live stream deteksi
- `GET /detect/target?book_id=<id>` -> deteksi single-frame (JSON)
- `GET /health` -> health check


Test pull github