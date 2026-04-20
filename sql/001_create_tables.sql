CREATE TABLE IF NOT EXISTS rak (
    id_rak INT PRIMARY KEY AUTO_INCREMENT,
    nama_rak VARCHAR(100) NOT NULL,
    posisi VARCHAR(120) NOT NULL
);

CREATE TABLE IF NOT EXISTS kamera (
    id_kamera INT PRIMARY KEY AUTO_INCREMENT,
    nama_kamera VARCHAR(100) NOT NULL,
    ip_address VARCHAR(255) NOT NULL,
    id_rak INT NOT NULL,
    priority INT NOT NULL DEFAULT 1,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_kamera_rak FOREIGN KEY (id_rak) REFERENCES rak(id_rak)
);

CREATE TABLE IF NOT EXISTS buku (
    id_buku INT PRIMARY KEY AUTO_INCREMENT,
    judul VARCHAR(200) NOT NULL,
    pengarang VARCHAR(150) NOT NULL,
    penerbit VARCHAR(150) NOT NULL,
    id_rak INT NOT NULL,
    CONSTRAINT fk_buku_rak FOREIGN KEY (id_rak) REFERENCES rak(id_rak)
);

CREATE TABLE IF NOT EXISTS dataset (
    id INT PRIMARY KEY AUTO_INCREMENT,
    image_path VARCHAR(255) NOT NULL,
    label_path VARCHAR(255) NOT NULL,
    split_type ENUM('train', 'val') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS detection_logs (
    id_log BIGINT PRIMARY KEY AUTO_INCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_buku INT NOT NULL,
    id_rak_target INT NOT NULL,
    id_kamera INT NOT NULL,
    detected_class VARCHAR(100),
    confidence DECIMAL(5, 4),
    is_match_target TINYINT(1) NOT NULL DEFAULT 0,
    notes VARCHAR(255),
    CONSTRAINT fk_logs_buku FOREIGN KEY (id_buku) REFERENCES buku(id_buku),
    CONSTRAINT fk_logs_kamera FOREIGN KEY (id_kamera) REFERENCES kamera(id_kamera)
);

CREATE INDEX idx_buku_judul ON buku (judul);
CREATE INDEX idx_buku_pengarang ON buku (pengarang);
CREATE INDEX idx_kamera_rak_active ON kamera (id_rak, is_active, priority);
