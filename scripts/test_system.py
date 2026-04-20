from __future__ import annotations

import argparse
import json
import os
from urllib.error import URLError
from urllib.request import urlopen

from dotenv import load_dotenv
from sqlalchemy import text

from infrastructure.database.mysql_client import DatabaseConfig, init_engine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Smoke test sistem pencarian dan deteksi buku.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:5000",
        help="Base URL aplikasi Flask yang sedang berjalan",
    )
    parser.add_argument(
        "--skip-http",
        action="store_true",
        help="Lewati pengujian endpoint HTTP dan hanya cek database",
    )
    return parser


def _build_db_engine():
    load_dotenv()
    config = DatabaseConfig(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        db_name=os.getenv("DB_NAME", "perpustakaan"),
    )
    return init_engine(config)


def run_db_checks() -> None:
    engine = _build_db_engine()
    with engine.connect() as connection:
        book_count = connection.execute(text("SELECT COUNT(*) FROM buku")).scalar_one()
        rack_count = connection.execute(text("SELECT COUNT(*) FROM rak")).scalar_one()
        camera_count = connection.execute(text("SELECT COUNT(*) FROM kamera")).scalar_one()

    print("[DB] Koneksi berhasil")
    print(f"[DB] Jumlah buku   : {book_count}")
    print(f"[DB] Jumlah rak    : {rack_count}")
    print(f"[DB] Jumlah kamera : {camera_count}")

    if book_count == 0 or rack_count == 0 or camera_count == 0:
        raise RuntimeError("Data inti kosong. Jalankan script setup database.")


def _fetch_json(url: str) -> dict:
    with urlopen(url, timeout=5) as response:
        payload = response.read().decode("utf-8")
    return json.loads(payload)


def run_http_checks(base_url: str) -> None:
    try:
        health = _fetch_json(f"{base_url}/health")
        print(f"[HTTP] /health -> {health}")

        detection = _fetch_json(f"{base_url}/detect/target?book_id=1")
        print(f"[HTTP] /detect/target?book_id=1 -> status={detection.get('status')}")
    except URLError as exc:
        raise RuntimeError(
            "Gagal akses endpoint HTTP. Pastikan aplikasi sedang berjalan dengan `python main.py`."
        ) from exc


def main() -> None:
    args = build_parser().parse_args()
    run_db_checks()
    if not args.skip_http:
        run_http_checks(args.base_url)
    print("Smoke test selesai.")


if __name__ == "__main__":
    main()
