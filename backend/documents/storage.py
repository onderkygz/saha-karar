"""Dosya saklama katmanı (F1 / EK-08).

Çift modlu saklama:
  - Yerel mod (OCI_ENABLED=false, varsayılan):
      backend/storage/documents/{user_id}_{doc_id}_{sha256[:16]}.{ext}
      (dosya içerikleri şifrelenmez, erişim chmod 600 ile kısıtlanır).
  - OCI Object Storage modu (OCI_ENABLED=true):
      oci://{bucket}/documents/{user_id}_{doc_id}_{sha256[:16]}.{ext}
      Kimlik doğrulama: OCI_CONFIG_FILE ayarlıysa config dosyasından,
      değilse InstancePrincipalsSecurityTokenSigner ile (Oracle VM içi).
      İmzalı görüntüleme bağlantısı: Pre-Authenticated Request (PAR, ObjectRead).
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Tuple

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

BACKEND_DIR = Path(__file__).resolve().parent.parent  # .../backend
load_dotenv(BACKEND_DIR / ".env")

STORAGE_DIR = Path(
    os.getenv("DOCUMENTS_STORAGE_DIR", str(BACKEND_DIR / "storage" / "documents"))
)
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = int(os.getenv("MAX_DOCUMENT_SIZE_MB", "10")) * 1024 * 1024
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "application/pdf"}
_EXT_MIME_MAP = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".pdf": "application/pdf",
}
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")

# Geriye dönük uyumluluk için modül sabitleri
OCI_ENABLED = os.getenv("OCI_ENABLED", "false").lower() == "true"
OCI_BUCKET = os.getenv("OCI_BUCKET_NAME", "")
OCI_REGION = os.getenv("OCI_REGION", "")
OCI_NAMESPACE = os.getenv("OCI_NAMESPACE", "")
OCI_PREFIX = "oci://"


def _is_oci_enabled() -> bool:
    return os.getenv("OCI_ENABLED", "false").lower() == "true"


def _oci_settings() -> dict[str, str]:
    namespace = os.getenv("OCI_NAMESPACE", "").strip()
    bucket = os.getenv("OCI_BUCKET_NAME", "").strip()
    region = os.getenv("OCI_REGION", "").strip()
    missing = [
        name
        for name, val in (
            ("OCI_NAMESPACE", namespace),
            ("OCI_BUCKET_NAME", bucket),
            ("OCI_REGION", region),
        )
        if not val
    ]
    if missing:
        raise RuntimeError(
            f"OCI Object Storage etkin ancak eksik ayar var: {', '.join(missing)}"
        )
    return {
        "namespace": namespace,
        "bucket": bucket,
        "region": region,
        "config_file": os.getenv("OCI_CONFIG_FILE", "").strip(),
        "config_profile": os.getenv("OCI_CONFIG_PROFILE", "DEFAULT").strip() or "DEFAULT",
    }


def _get_oci_client(settings: dict[str, str] | None = None) -> Any:
    """OCI ObjectStorageClient oluşturur (lazy import).

    OCI_CONFIG_FILE ayarlıysa config dosyasından, değilse Oracle VM içi
    InstancePrincipalsSecurityTokenSigner ile kimlik doğrular.
    """
    cfg = settings or _oci_settings()
    try:
        import oci
    except ImportError as exc:
        raise RuntimeError(
            "OCI Object Storage için 'oci' Python paketi kurulu olmalıdır."
        ) from exc

    if cfg["config_file"]:
        config = oci.config.from_file(
            file_location=cfg["config_file"],
            profile_name=cfg["config_profile"],
        )
        if cfg["region"] and not config.get("region"):
            config["region"] = cfg["region"]
        return oci.object_storage.ObjectStorageClient(config)

    signer = oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
    return oci.object_storage.ObjectStorageClient(
        config={"region": cfg["region"]},
        signer=signer,
    )


def _create_par_details(
    name: str,
    object_name: str,
    time_expires: datetime,
) -> Any:
    import oci
    from oci.object_storage.models import CreatePreauthenticatedRequestDetails

    return CreatePreauthenticatedRequestDetails(
        name=name,
        object_name=object_name,
        access_type=CreatePreauthenticatedRequestDetails.ACCESS_TYPE_OBJECT_READ,
        time_expires=time_expires,
    )


def _parse_oci_uri(file_path: str) -> Tuple[str, str]:
    """oci://{bucket}/{object_name} biçimini (bucket, object_name) olarak ayırır."""
    remainder = file_path[len(OCI_PREFIX) :]
    if "/" not in remainder:
        raise ValueError(f"Geçersiz OCI URI biçimi: {file_path}")
    bucket, object_name = remainder.split("/", 1)
    if not bucket or not object_name:
        raise ValueError(f"Geçersiz OCI URI biçimi: {file_path}")
    return bucket, object_name


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ext(filename: str) -> str:
    return Path(filename).suffix.lower()


def _content_type_for(filename: str) -> str:
    return _EXT_MIME_MAP.get(_ext(filename), "application/octet-stream")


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
    """Dosyayı yerel dizine veya OCI Object Storage'a kaydeder.

    Dönen değer:
      - Yerel mod: storage/documents/{user_id}_{doc_id}_{sha256[:16]}{ext}
      - OCI modu : oci://{bucket}/documents/{user_id}_{doc_id}_{sha256[:16]}{ext}
    """
    if not file_bytes:
        raise ValueError("Boş dosya içeriği kaydedilemez.")
    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError(
            f"Dosya boyutu {MAX_FILE_SIZE // (1024 * 1024)} MB'ı aşamaz."
        )
    sha256_hex = _sha256(file_bytes)
    name = _safe_filename(user_id, doc_id, sha256_hex, filename)

    if _is_oci_enabled():
        settings = _oci_settings()
        client = _get_oci_client(settings)
        object_name = f"documents/{name}"
        client.put_object(
            namespace_name=settings["namespace"],
            bucket_name=settings["bucket"],
            object_name=object_name,
            put_object_body=file_bytes,
            content_type=_content_type_for(filename),
        )
        return f"{OCI_PREFIX}{settings['bucket']}/{object_name}"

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
    """Dosyayı OCI Object Storage'dan veya yerel dosya sisteminden siler.

    Başarıyla silindi veya zaten yoksa True, silme başarısız olduysa False.
    """
    if file_path.startswith(OCI_PREFIX):
        try:
            bucket, object_name = _parse_oci_uri(file_path)
            settings = _oci_settings()
            client = _get_oci_client(settings)
            client.delete_object(
                namespace_name=settings["namespace"],
                bucket_name=bucket,
                object_name=object_name,
            )
            return True
        except Exception as exc:
            if getattr(exc, "status", None) == 404:
                return True
            logger.warning("OCI nesne silme hatası (%s): %s", file_path, exc)
            return False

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
    """Kısa ömürlü imzalı indirme URL'si döner.

    - OCI URI (oci://...): Pre-Authenticated Request (PAR, ObjectRead) tam URL'si.
    - Yerel yol: /api/v1/documents/download/{doc_id}?exp={ts}&sig={hmac_sha256}
    """
    if file_path.startswith(OCI_PREFIX):
        bucket, object_name = _parse_oci_uri(file_path)
        settings = _oci_settings()
        client = _get_oci_client(settings)
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(seconds=expiry_seconds)
        par_name = f"saha-karar-doc-{int(now.timestamp())}-{Path(object_name).stem[:24]}"
        details = _create_par_details(
            name=par_name,
            object_name=object_name,
            time_expires=expires_at,
        )
        resp = client.create_preauthenticated_request(
            namespace_name=settings["namespace"],
            bucket_name=bucket,
            create_preauthenticated_request_details=details,
        )
        full_path = getattr(resp.data, "full_path", None)
        if full_path:
            return full_path
        access_uri = getattr(resp.data, "access_uri", "")
        return f"https://objectstorage.{settings['region']}.oraclecloud.com{access_uri}"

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
    """Göreli yerel dosya yolunu mutlak dosya sistemi yoluna çevirir."""
    if file_path.startswith(OCI_PREFIX):
        raise ValueError(
            f"OCI nesnesi yerel dosya yoluna çevrilemez: {file_path}"
        )
    return BACKEND_DIR / file_path
