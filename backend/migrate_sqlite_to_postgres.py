"""Eski SQLite sessions verisini yeni PostgreSQL sessions tablosuna kopyalar (F1).

Kullanim:
    python backend/migrate_sqlite_to_postgres.py

Akis:
  1. backend/data/saha_karar.db (veya SQLITE_PATH ortam degiskeni)'deki eski
     `sessions` tablosunu okur (id, created_at, updated_at, data_json).
  2. Her satiri yeni `sessions` tablosuna kopyalar (id -> session_id mapleme).
  3. ON CONFLICT (session_id) upsert ile calistirilir.
  4. Istege bagli geri donus (rollback): kopyalanan satirleri yeni tablodan siler.

Not: Bu beti calistirmak icin PostgreSQL'in calismasi ve alembic ile
0001 migration'unun uygulanmis olmasi gerekir.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from sqlalchemy import text

from db.base import SessionLocal

BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")


def _sqlite_path() -> Path:
    return Path(os.getenv("SQLITE_PATH", str(BACKEND_DIR / "data" / "saha_karar.db")))


def read_sqlite_sessions(path: Path) -> list[dict]:
    """Eski SQLite sessions tablosunu okur. Dosya yoksa bos liste dondurur."""
    if not path.exists():
        return []
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT id, created_at, updated_at, data_json FROM sessions"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def copy_to_postgres(sessions: list[dict]) -> list[str]:
    """Yeni sessions tablosuna kopyalar; kopyalanan session_id'leri dondurur."""
    copied_ids: list[str] = []
    with SessionLocal() as db:
        for row in sessions:
            db.execute(
                text(
                    "INSERT INTO sessions (session_id, created_at, updated_at, data_json) "
                    "VALUES (:session_id, :created_at, :updated_at, :data_json) "
                    "ON CONFLICT (session_id) DO UPDATE SET "
                    "created_at = EXCLUDED.created_at, "
                    "updated_at = EXCLUDED.updated_at, "
                    "data_json = EXCLUDED.data_json"
                ),
                {
                    "session_id": row["id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "data_json": row["data_json"],
                },
            )
            copied_ids.append(row["id"])
        db.commit()
    return copied_ids


def rollback(copied_ids: list[str]) -> None:
    """Kopyalanan satirleri yeni sessions tablosundan siler (geri donus)."""
    if not copied_ids:
        return
    with SessionLocal() as db:
        db.execute(
            text("DELETE FROM sessions WHERE session_id = ANY(:ids)"),
            {"ids": copied_ids},
        )
        db.commit()


def main() -> None:
    path = _sqlite_path()
    sessions = read_sqlite_sessions(path)
    print(f"SQLite sessions okundu: {len(sessions)} (kaynak: {path})")
    if not sessions:
        print("Kopyalanacak veri yok. Islem iptal.")
        return

    copied_ids = copy_to_postgres(sessions)
    print(f"PostgreSQL sessions tablosuna kopyalandi: {len(copied_ids)} satir")

    cevap = input("Geri al (rollback) yapilsin mi? [y/N]: ").strip().lower()
    if cevap == "y":
        rollback(copied_ids)
        print(f"Rollback tamamlandi: {len(copied_ids)} satir silindi.")
    else:
        print("Rollback atlandi; veriler kalici.")


if __name__ == "__main__":
    main()
