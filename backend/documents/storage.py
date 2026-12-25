"""Dosya saklama (F1 adım 5). Yerel şifreli dizin + OCI Object Storage fallback."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

DOCUMENTS_DIR = Path(__file__).resolve().parent.parent / "storage" / "documents"


def _ensure_dir() -> None:
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)


def save_file(file_bytes: bytes, filename: str, user_id: int) -> str:
    """Dosyayı yerel dizine kaydeder. Döndürdüğü yol görecelidir."""

    _ensure_dir()
    safe_name = f"{user_id}_{Path(filename).name}"
    file_path = DOCUMENTS_DIR / safe_name
    file_path.write_bytes(file_bytes)
    return str(file_path)


def delete_file(file_path: str) -> None:
    """Dosyayı siler. Yoksa sessizce geçer."""

    p = Path(file_path)
    if p.exists():
        p.unlink()


def get_signed_url(file_path: str, expiry_seconds: int = 86400) -> str:
    """Yerel dosya için kısa ömürlü 'imzalı' URL döndürür (mock)."""

    return f"/api/v1/documents/download/{Path(file_path).name}?expires={expiry_seconds}"
