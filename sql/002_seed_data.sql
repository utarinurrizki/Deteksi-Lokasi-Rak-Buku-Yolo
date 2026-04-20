INSERT INTO rak (nama_rak, posisi)
VALUES
('Rak A', 'Lantai 1 - Baris A'),
('Rak B', 'Lantai 1 - Baris B'),
('Rak C', 'Lantai 2 - Baris A')
ON DUPLICATE KEY UPDATE nama_rak = VALUES(nama_rak);

INSERT INTO kamera (nama_kamera, ip_address, id_rak, priority, is_active)
VALUES
('Kamera Rak A', '0', 1, 1, 1),
('Kamera Rak B', '0', 2, 1, 1),
('Kamera Rak C', '0', 3, 1, 1)
ON DUPLICATE KEY UPDATE nama_kamera = VALUES(nama_kamera);

INSERT INTO buku (judul, pengarang, penerbit, id_rak)
VALUES
('Algoritma Dasar', 'S. Nugroho', 'Informatika Press', 1),
('Basis Data Lanjut', 'A. Pratama', 'Tekno Pustaka', 2),
('Computer Vision Praktis', 'R. Saputra', 'Vision Media', 3),
('Machine Learning untuk Pemula', 'D. Kurnia', 'AI Nusantara', 3),
('Sistem Operasi Modern', 'F. Ramadhan', 'CS Books', 1)
ON DUPLICATE KEY UPDATE judul = VALUES(judul);
