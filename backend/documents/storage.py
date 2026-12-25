"""Dosya saklama katmanı (F1).

Yerel saklama: backend/storage/documents/ (dosya içerikleri şifrelenmez,
erişim dosya sistemi izinleriyle kısıtlanır).
Dosya adı şablonu: {user_id}_{doc_id}_{sha256[:16]}.{ext}
OCI Object Storage fallback arayüzü EK-08 için hazır tutulur; şu an yerel
saklama etkindir.
"""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent  # .../backend
load_dotenv(BACKEND_DIR / ".env")

STORAGE_DIR = Path(
    os.getenv("DOCUMENTS_STORAGE_DIR", str(BACKEND_DIR / "storage" / "documents"))
)
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = int(os.getenv("MAX_DOCUMENT_SIZE_MB", "10")) * 1024 * 1024
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "application/pdf"}
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")

# OCI Object Storage yapılandırması (EK-08 fallback, şu an pasif)
OCI_ENABLED = os.getenv("OCI_ENABLED", "false").lower() == "true"
OCI_BUCKET = os.getenv("OCI_BUCKET_NAME", "")
OCI_REGION = os.getenv("OCI_REGION", "")
OCI_NAMESPACE = os.getenv("OCI_NAMESPACE", "")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ext(filename: str) -> str:
    return Path(filename).suffix.lower()


def _safe_filename(user_id: int, doc_id: int, sha256_hex: str, filename: str) -> str:
    ext = _ext(filename)
    if ext not in ALLOWED_EXTENSIONS:
        ext = ".bin"
    return f"{user_id}_{doc_id}_{sha256_hex[:16]}{ext}"


def save_file(
    file_bytes: bytes,
    filename: str,
    user_id: int,
    doc_id: int,
) -> str:
    """Dosyayı yerel saklama dizinine kaydeder ve göreli dosya yolunu döner.

    Dönen değer: storage/documents/{user_id}_{doc_id}_{sha256[:16]}{ext}
    """
    if not file_bytes:
        raise ValueError("Boş dosya içeriği kaydedilemez.")
    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError(
            f"Dosya boyutu {MAX_FILE_SIZE // (1024 * 1024)} MB'ı aşamaz."
        )
    sha256_hex = _sha256(file_bytes)
    name = _safe_filename(user_id, doc_id, sha256_hex, filename)
    dest = STORAGE_DIR / name
    if dest.exists():
        raise FileExistsError(f"Dosya zaten mevcut: {dest}")
    dest.write_bytes(file_bytes)
    # Dosya erişimini sadece sahibiyle sınırla (rw-------)
    try:
        os.chmod(dest, 0o600)
    except OSError:
        pass
    return str(dest.relative_to(BACKEND_DIR))


def delete_file(file_path: str) -> bool:
    """Dosya sisteminden dosyayı siler.

    Başarıyla silindi veya zaten yoksa True, silme başarısız olduysa False.
    """
    path = BACKEND_DIR / file_path
    try:
        if path.exists():
            path.unlink()
        return True
    except FileNotFoundError:
        return True
    except OSError:
        return False


def get_signed_url(file_path: str, expiry_seconds: int = 86400) -> str:
    """Kısa ömürlü imzalı indirme URL'si döner (yerel saklama simülasyonu).

    URL: /api/v1/documents/download/{doc_id}?exp={ts}&sig={hmac_sha256}
    İmza SECRET_KEY ile üretilir; süre dolduğunda geçersiz olur.
    """
    path = Path(file_path)
    parts = path.name.split("_")
    if len(parts) < 3:
        raise ValueError(f"Geçersiz dosya adı biçimi: {path.name}")
    try:
        doc_id = int(parts[1])
    except ValueError as exc:
        raise ValueError(f"Dosya adından doc_id çözümlenemedi: {path.name}") from exc

    now = datetime.now(timezone.utc)
    expiry = now + timedelta(seconds=expiry_seconds)
    exp_ts = int(expiry.timestamp())
    message = f"{doc_id}:{exp_ts}".encode("utf-8")
    sig = hmac.new(
        SECRET_KEY.encode("utf-8"), message, hashlib.sha256
    ).hexdigest()
    return f"/api/v1/documents/download/{doc_id}?exp={exp_ts}&sig={sig}"


def resolve_absolute_path(file_path: str) -> Path:
    """Göreli dosya yolunu mutlak dosya sistemi yoluna çevirir."""
    return BACKEND_DIR / file_path
