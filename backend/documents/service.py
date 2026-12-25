"""Mesleki belge iş mantığı (F1 adım 5)."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from db.database import get_db
from db.models import ProfessionalDocument, Subscription, User
from documents.storage import save_file, delete_file, get_signed_url


class DocumentService:
    """Mesleki belge işlemleri."""

    KABUL_EDILEN_FORMATLAR = {"image/jpeg", "image/png", "application/pdf"}
    MAKS_BOYUT = 10 * 1024 * 1024  # 10 MB

    @staticmethod
    def upload(
        db: Session,
        user: User,
        file_bytes: bytes,
        filename: str,
        content_type: str,
        document_type: str,
    ) -> ProfessionalDocument:
        """Belge yükle ve 'beklemede' olarak kaydet."""

        if content_type not in DocumentService.KABUL_EDILEN_FORMATLAR:
            raise ValueError("Desteklenmeyen dosya formatı.")

        if len(file_bytes) > DocumentService.MAKS_BOYUT:
            raise ValueError("Dosya boyutu 10 MB'ı geçemez.")

        file_path = save_file(file_bytes, filename, user.id)
        sha256 = hashlib.sha256(file_bytes).hexdigest()

        doc = ProfessionalDocument(
            user_id=user.id,
            document_type=document_type,
            file_path=file_path,
            sha256=sha256,
            status="beklemede",
            created_at=datetime.now(timezone.utc),
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return doc

    @staticmethod
    def get_pending(db: Session) -> List[ProfessionalDocument]:
        """Onay bekleyen belgeleri döndür."""

        return (
            db.query(ProfessionalDocument)
            .filter(ProfessionalDocument.status == "beklemede")
            .order_by(ProfessionalDocument.created_at.asc())
            .all()
        )

    @staticmethod
    def decide(
        db: Session,
        document_id: int,
        decision: str,
        gerekce: Optional[str],
        admin_user: User,
    ) -> ProfessionalDocument:
        """Onay veya red kararı."""

        doc = db.query(ProfessionalDocument).filter(ProfessionalDocument.id == document_id).first()
        if not doc:
            raise ValueError("Belge bulunamadı.")

        if decision not in ("onaylandi", "reddedildi"):
            raise ValueError("Geçersiz karar.")

        doc.status = decision
        doc.rejection_reason = gerekce if decision == "reddedildi" else None
        doc.admin_decision_at = datetime.now(timezone.utc)

        if decision == "onaylandi":
            sub = db.query(Subscription).filter(Subscription.user_id == doc.user_id).first()
            if sub:
                sub.status = "pending_document"

        db.commit()
        db.refresh(doc)
        return doc

    @staticmethod
    def get_user_documents(db: Session, user_id: int) -> List[ProfessionalDocument]:
        """Kullanıcının belgelerini listele."""

        return (
            db.query(ProfessionalDocument)
            .filter(ProfessionalDocument.user_id == user_id)
            .order_by(ProfessionalDocument.created_at.desc())
            .all()
        )

    @staticmethod
    def delete_user_document(db: Session, document_id: int, user_id: int) -> bool:
        """Kullanıcının kendi belgesini sil."""

        doc = (
            db.query(ProfessionalDocument)
            .filter(ProfessionalDocument.id == document_id, ProfessionalDocument.user_id == user_id)
            .first()
        )
        if not doc:
            return False

        delete_file(doc.file_path)
        db.delete(doc)
        db.commit()
        return True
