# Implementation Plan

## Sistem Pencarian dan Deteksi Letak Buku Menggunakan YOLO Berbasis Kamera/CCTV

Dokumen ini menjadi panduan implementasi teknis dari tahap setup sampai siap evaluasi skripsi, dengan fokus maintainability dan scalable design.

---

## 1. Tujuan, Scope, dan KPI

### 1.1 Tujuan Utama
- Membangun sistem pencarian buku yang mampu menampilkan lokasi rak buku melalui kamera/CCTV.
- Mengintegrasikan data buku-rak-kamera dari database dengan deteksi objek YOLO secara real-time.

### 1.2 Scope v1 (Wajib)
- Pencarian buku berdasarkan keyword.
- Menampilkan detail buku dan lokasi rak.
- Pemilihan kamera berdasarkan rak target.
- Menampilkan live stream kamera dengan overlay deteksi rak target.

### 1.3 Scope v2 (Opsional Pengembangan)
- Multi-kamera per rak dengan strategi pemilihan lanjutan.
- Object tracking.
- Dashboard analitik deteksi.
- Deteksi buku langsung (bukan hanya rak).

### 1.4 KPI Teknis
- Akurasi deteksi rak (precision/recall/mAP).
- Latency dari klik deteksi sampai bbox tampil.
- FPS minimum streaming dan inferensi.
- Tingkat keberhasilan end-to-end flow.

---

## 2. Arsitektur Sistem (Layered/Clean)

### 2.1 Presentation Layer
Tanggung jawab:
- UI pencarian buku.
- UI hasil dan detail buku.
- UI live kamera.
- UI admin dataset/training.

Teknologi:
- Flask (server-side rendering) + Tailwind CSS.

### 2.2 Application Layer
Tanggung jawab:
- Orkestrasi flow pencarian.
- Integrasi DB -> pemetaan rak -> pemilihan kamera -> YOLO.
- Validasi use-case dan aturan bisnis.

Contoh service:
- `BookService`
- `CameraService`
- `DetectionService`
- `DatasetService`
- `TrainingService`

### 2.3 Domain Layer
Tanggung jawab:
- Entitas inti: Buku, Rak, Kamera, Deteksi.
- Aturan domain: mapping buku->rak, rak->kamera, validasi class target.

### 2.4 Infrastructure Layer
Tanggung jawab:
- Koneksi MySQL.
- Integrasi Ultralytics YOLO.
- Akses OpenCV stream.
- File system untuk dataset, hasil training, dan weights.

---

## 3. Struktur Folder Project

```text
project/
├── app/
│   ├── controllers/
│   ├── services/
│   ├── repositories/
│   ├── dto/
│   └── templates/
├── domain/
│   ├── entities/
│   └── logic/
├── infrastructure/
│   ├── database/
│   ├── yolo/
│   ├── camera/
│   └── storage/
├── dataset/
│   ├── images/
│   │   ├── train/
│   │   └── val/
│   ├── labels/
│   │   ├── train/
│   │   └── val/
│   └── data.yaml
├── weights/
├── logs/
├── tests/
├── config/
├── main.py
└── requirements.txt
```

Catatan:
- `controllers` hanya menerima request/response.
- Seluruh logika proses ditempatkan di `services`.
- Akses data langsung ke DB melalui `repositories`.

---

## 4. Desain Database (MySQL)

### 4.1 Tabel `rak`
- `id_rak` (PK)
- `nama_rak`
- `posisi`

### 4.2 Tabel `kamera`
- `id_kamera` (PK)
- `nama_kamera`
- `ip_address` atau `device_id`
- `id_rak` (FK -> rak.id_rak)
- `priority` (opsional, default 1)
- `is_active` (boolean)

### 4.3 Tabel `buku`
- `id_buku` (PK)
- `judul`
- `pengarang`
- `penerbit`
- `id_rak` (FK -> rak.id_rak)

### 4.4 Tabel `dataset` (opsional)
- `id` (PK)
- `image_path`
- `label_path`
- `split_type` (train/val)
- `created_at`

### 4.5 Tabel `detection_logs` (disarankan)
- `id_log` (PK)
- `timestamp`
- `id_buku`
- `id_rak_target`
- `id_kamera`
- `detected_class`
- `confidence`
- `is_match_target`
- `notes`

---

## 5. End-to-End Flow Sistem

1. User membuka halaman pencarian.
2. User memasukkan keyword judul/pengarang.
3. Sistem query ke tabel `buku`.
4. User memilih buku dari hasil.
5. Sistem mengambil `id_rak` dari buku.
6. Sistem memilih kamera aktif berdasarkan `id_rak`.
7. Stream kamera dijalankan.
8. Tiap frame diproses oleh YOLO.
9. Hasil deteksi difilter:
   - `confidence > threshold`
   - class sesuai rak target
10. UI menampilkan bbox:
   - Hijau jika class = target rak
   - Merah jika bukan target
11. Sistem menyimpan log deteksi.

---

## 6. Rencana Implementasi Fitur per Modul

### 6.1 Modul Pencarian Buku
Komponen:
- Endpoint: `GET /search`
- Service: `BookService.search(keyword)`

Acceptance criteria:
- Pencarian dengan keyword menampilkan hasil relevan.
- Jika keyword kosong, tampilkan error validasi.

### 6.2 Modul Detail Buku & Lokasi
Komponen:
- Endpoint: `GET /books/<id_buku>`
- Service: `BookService.get_book_detail(id_buku)`

Acceptance criteria:
- Detail buku tampil lengkap.
- Informasi rak muncul jelas.

### 6.3 Modul Pemilihan Kamera
Komponen:
- Service: `CameraService.get_camera_by_rack(id_rak)`
- Strategi default: kamera `is_active=true` dengan `priority` tertinggi.

Acceptance criteria:
- Selalu memilih 1 kamera terbaik untuk rak target.
- Jika kamera tidak tersedia, tampilkan pesan fallback.

### 6.4 Modul Live Detection
Komponen:
- Endpoint stream: `GET /detect/live?id_buku=<id>`
- Service: `DetectionService.detect_stream(camera, target_rak)`
- Wrapper model: `YoloDetector` di infrastructure.

Acceptance criteria:
- Stream tampil real-time.
- Bounding box dan label muncul konsisten.
- Warna bbox sesuai logika target/non-target.

### 6.5 Modul Admin Dataset
Komponen:
- Upload image dataset.
- Simpan metadata image/label.
- Validasi dataset sebelum training.

Acceptance criteria:
- Upload file sukses dan tersimpan.
- Dataset validator mendeteksi mismatch.

### 6.6 Modul Training
Komponen:
- Service: `TrainingService.train(config)`
- Command/script training terpisah.

Acceptance criteria:
- Training dapat dijalankan ulang.
- File `best.pt` tersimpan otomatis.

---

## 7. Pipeline Dataset & Training

### 7.1 Format Dataset
- Mengikuti standar YOLO:
  - `dataset/images/{train,val}`
  - `dataset/labels/{train,val}`
  - `dataset/data.yaml`

### 7.2 Validasi Dataset (Wajib sebelum training)
- Jumlah image == jumlah label per split.
- Tidak ada file kosong.
- Class ID valid dan konsisten dengan `data.yaml`.

### 7.3 Proses Training
1. Load `data.yaml`.
2. Load model awal (`yolov8n.pt`).
3. Jalankan training.
4. Simpan hasil ke `weights/`.
5. Evaluasi metrik val.

### 7.4 Rekomendasi Awal Hyperparameter
- Model: `yolov8n`
- Epoch: 50-100
- Image size: 640
- Batch: sesuaikan VRAM
- Optimizer dan augmentasi default Ultralytics terlebih dahulu

---

## 8. Logika Deteksi dan Filtering

### 8.1 Input
- Frame BGR dari OpenCV.

### 8.2 Proses
- Inferensi model YOLO.
- Ekstraksi hasil: `bbox`, `confidence`, `class_id`, `class_name`.
- Filtering:
  - Confidence threshold (contoh 0.5).
  - Hanya class relevan dengan target rak.

### 8.3 Output
- Frame dengan overlay bbox + label + confidence.
- Status match target untuk UI dan log.

---

## 9. Error Handling & Logging

### 9.1 Kasus Error Utama
- Kamera tidak aktif / stream gagal dibuka.
- Model weight tidak ditemukan.
- Query DB gagal.
- Dataset invalid.

### 9.2 Strategi Penanganan
- Tampilkan pesan error yang ramah user.
- Catat stack trace ringkas untuk developer.
- Sediakan fallback kamera jika tersedia.

### 9.3 Logging
- Simpan log per request penting.
- Simpan log deteksi untuk evaluasi akurasi dan performa.

---

## 10. Testing Strategy

### 10.1 Unit Test
- Service logic:
  - `BookService`
  - `CameraService`
  - `DatasetService`
  - `DetectionService` (mock model)

### 10.2 Integration Test
- Endpoint search + detail buku + mapping kamera.
- DB interaction dan validasi data.

### 10.3 System Test (End-to-End)
- Flow lengkap: cari buku -> pilih -> live deteksi.
- Uji dengan beberapa kondisi pencahayaan/kamera.

### 10.4 Performance Test
- Latency inferensi.
- FPS rata-rata.
- Waktu loading stream.

---

## 11. Roadmap Implementasi (9 Minggu)

### Minggu 1
- Finalisasi requirement, KPI, arsitektur, setup environment.

### Minggu 2
- Implement schema DB + migration + seed data.

### Minggu 3
- Implement UI pencarian + endpoint search + detail buku.

### Minggu 4
- Implement mapping kamera + fallback + validasi error.

### Minggu 5
- Siapkan dataset + labeling + dataset validation script.

### Minggu 6
- Training model + evaluasi awal + pemilihan model final.

### Minggu 7
- Integrasi live stream OpenCV + YOLO + overlay UI.

### Minggu 8
- Hardening logging, testing, optimasi threshold/performa.

### Minggu 9
- Dokumentasi skripsi, final evaluasi, persiapan demo sidang.

---

## 12. Definisi Done

Project dinyatakan selesai minimum jika:
- User dapat mencari buku dan melihat rak.
- Sistem dapat memilih kamera sesuai rak target.
- Live stream berjalan dan menampilkan bbox deteksi.
- Logika warna target/non-target berjalan benar.
- Error utama tertangani dengan baik.
- Tersedia hasil evaluasi akurasi dan performa.
- Dokumentasi teknis siap untuk lampiran skripsi.

---

## 13. Next Action yang Direkomendasikan

1. Buat skeleton folder dan file dasar sesuai arsitektur.
2. Implement DB schema + seed data dummy.
3. Implement search flow terlebih dahulu sebelum YOLO.
4. Lanjutkan integrasi kamera dan deteksi setelah data layer stabil.
5. Kunci KPI lalu mulai eksperimen training terukur.
