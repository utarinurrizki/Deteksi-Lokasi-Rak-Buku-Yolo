from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.engine import Connection

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from infrastructure.database.mysql_client import DatabaseConfig, init_engine


def _split_sql_statements(sql_text: str) -> list[str]:
    statements = []
    current = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        current.append(line)
        if stripped.endswith(";"):
            statements.append("\n".join(current).strip())
            current = []

    tail = "\n".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def _execute_sql_file(connection: Connection, path: Path) -> None:
    sql_text = path.read_text(encoding="utf-8")
    statements = _split_sql_statements(sql_text)
    for statement in statements:
        connection.execute(text(statement))


def _build_db_config() -> DatabaseConfig:
    load_dotenv()
    return DatabaseConfig(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        db_name=os.getenv("DB_NAME", "perpustakaan"),
    )


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    sql_dir = root / "sql"
    migration_file = sql_dir / "001_create_tables.sql"
    seed_file = sql_dir / "002_seed_data.sql"

    if not migration_file.exists() or not seed_file.exists():
        raise FileNotFoundError("File SQL migration/seed tidak ditemukan di folder sql/")

    engine = init_engine(_build_db_config())
    with engine.begin() as connection:
        _execute_sql_file(connection, migration_file)
        _execute_sql_file(connection, seed_file)

    print("Setup database selesai: migration + seed berhasil dijalankan.")


if __name__ == "__main__":
    main()
