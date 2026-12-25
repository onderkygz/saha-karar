"""İş mantığı katmanı (F1) — mesleki belge yönetimi.

İşlevler:
  upload_document   : dosya kaydı, SHA-256 hesaplama, professional_documents'a beklemede yazma
  approve_document  : onay / red, durum güncelleme, gerekçe kaydı
  get_document_url  : kısa ömürlü imzalı URL oluşturma (24 saat)
  delete_document   : dosya sistemi ve DB'den silme
  get_pending_documents : beklemede durumdaki belgeleri listele
  get_user_documents  : kullanıcısına ait belgeleri listele
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import HTTPException, status, UploadFile
from sqlalchemy.orm import Session

from db.models import AuditLog, ProfessionalDocument, Subscription, User
from documents.storage import (
    ALLOWED_MIME_TYPES,
    ALLOWED_EXTENSIONS,
    delete_file,
    get_signed_url,
    save_file,
)
from documents.validation import validate_document

_DOCUMENT_STATUSES = {"beklemede", "onaylandi", "reddedildi"}
_MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def _mime_for_filename(filename: str) -> str:
    from pathlib import Path

    ext = Path(filename).suffix.lower()
    mapping = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".pdf": "application/pdf",
    }
    return mapping.get(ext, "application/octet-stream")


def _audit(
    db: Session,
    user: Optional[User],
    action: str,
    target_table: str,
    target_id: Optional[str],
) -> None:
    db.add(
        AuditLog(
            user_id=user.id if user else None,
            action=action,
            target_table=target_table,
            target_id=str(target_id) if target_id is not None else None,
            created_at=datetime.now(timezone.utc),
        )
    )


def upload_document(
    user: User,
    file: UploadFile,
    document_type: str,
    db: Session,
) -> ProfessionalDocument:
    """Mesleki belge yükler ve professional_documents'a 'beklemede' yazar."""
    if not document_type or not document_type.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="document_type zorunludur."
        )
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Dosya adı eksik."
        )

    raw = file.file.read()
    if not raw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Boş dosya yüklendi."
        )
    if len(raw) > _MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Dosya boyutu 10 MB'ı aşamaz.",
        )

    mime_type = file.content_type or _mime_for_filename(file.filename)
    if mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Desteklenmeyen dosya türü (JPEG/PNG/PDF).",
        )
    from pathlib import Path

    if Path(file.filename).suffix.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Desteklenmeyen dosya uzantısı (JPEG/PNG/PDF).",
        )

    validation = validate_document(raw, file.filename, mime_type)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": "Belge doğrulama kontrolleri geçilemedi.",
                "errors": validation.errors,
                "checks": validation.checks,
            },
        )

    sha256_hex = hashlib.sha256(raw).hexdigest()

    existing = (
        db.query(ProfessionalDocument)
        .filter(
            ProfessionalDocument.user_id == user.id,
            ProfessionalDocument.sha256 == sha256_hex,
        )
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Aynı içeriğe sahip bir belge zaten kayıtlı.",
        )

    doc = ProfessionalDocument(
        user_id=user.id,
        document_type=document_type.strip(),
        file_path="",
        sha256=sha256_hex,
        status="beklemede",
        rejection_reason=None,
        admin_decision_at=None,
    )
    db.add(doc)
    db.flush()

    relative_path = save_file(raw, file.filename, user.id, doc.id)
    doc.file_path = relative_path

    db.add(
        AuditLog(
            user_id=user.id,
            action="document_upload",
            target_table="professional_documents",
            target_id=str(doc.id),
            created_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
    db.refresh(doc)
    return doc


def _get_document(db: Session, doc_id: int) -> ProfessionalDocument:
    doc = db.get(ProfessionalDocument, doc_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Belge bulunamadı.")
    return doc


def approve_document(
    doc_id: int,
    admin_id: int,
    decision: str,
    db: Session,
) -> ProfessionalDocument:
    """Belgeyi onaylar veya reddeder; gerekçe ve admin karar zamanını kaydeder."""
    if decision not in ("onayla", "red"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="decision 'onayla' veya 'red' olmalıdır.",
        )
    doc = _get_document(db, doc_id)
    admin = db.get(User, admin_id)
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Yönetici bulunamadı."
        )

    old_status = doc.status
    now = datetime.now(timezone.utc)
    if decision == "onayla":
        doc.status = "onaylandi"
        doc.rejection_reason = None
    else:
        doc.status = "reddedildi"
        doc.rejection_reason = "Yönetici tarafından reddedildi."
    doc.admin_decision_at = now

    db.add(
        AuditLog(
            user_id=admin_id,
            action=f"document_{decision}",
            target_table="professional_documents",
            target_id=str(doc.id),
            created_at=now,
        )
    )
    db.commit()
    db.refresh(doc)
    return doc


def get_document_url(doc_id: int, db: Session) -> str:
    """Belge için kısa ömürlü imzalı indirme URL'si döner (24 saat)."""
    doc = _get_document(db, doc_id)
    return get_signed_url(doc.file_path, expiry_seconds=86400)


def delete_document(doc_id: int, db: Session) -> bool:
    """Dosya sisteminden ve veritabanından belgeyi siler."""
    doc = _get_document(db, doc_id)
    file_path = doc.file_path
    db.delete(doc)
    db.commit()
    if file_path:
        delete_file(file_path)
    return True


def get_pending_documents(db: Session) -> List[ProfessionalDocument]:
    """'beklemede' durumdaki tüm belgeleri döner (en yeni önce)."""
    return (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.status == "beklemede")
        .order_by(ProfessionalDocument.created_at.desc())
        .all()
    )


def get_user_documents(user: User, db: Session) -> List[ProfessionalDocument]:
    """Kullanıcısına ait tüm belgeleri döner (en yeni önce)."""
    return (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.user_id == user.id)
        .order_by(ProfessionalDocument.created_at.desc())
        .all()
    )
