"""Bekletme ve otomatik silme politikası (F1 adım 5)."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import List

from sqlalchemy.orm import Session

from db.database import SessionLocal
from db.models import ProfessionalDocument, Subscription, User
from documents.storage import delete_file


BEKLETME_GUNU = 7
UYELIK_BITIS_SONRA_GUN = 14


def is_eligible_for_deletion(db: Session, doc: ProfessionalDocument) -> bool:
    """Belgenin silinebilir olup olmadığını kontrol eder."""

    simdi = datetime.now(timezone.utc)

    # 1. Reddedildi ve 1 hafta geçtiyse
    if doc.status == "reddedildi" and doc.created_at:
        if (simdi - doc.created_at.replace(tzinfo=timezone.utc)) >= timedelta(days=BEKLETME_GUNU):
            return True

    # 2. Beklemede ve 1 hafta geçtiyse (otomatik red sayılır)
    if doc.status == "beklemede" and doc.created_at:
        if (simdi - doc.created_at.replace(tzinfo=timezone.utc)) >= timedelta(days=BEKLETME_GUNU):
            return True

    # 3. Onaylandı, üyelik bitti ve 14 gün içinde yenilenmediyse
    if doc.status == "onaylandi":
        sub = db.query(Subscription).filter(Subscription.user_id == doc.user_id).first()
        if sub and sub.status == "expired" and sub.ended_at:
            bitis = sub.ended_at.replace(tzinfo=timezone.utc) if sub.ended_at.tzinfo is None else sub.ended_at
            if (simdi - bitis) >= timedelta(days=UYELIK_BITIS_SONRA_GUN):
                return True

    return False


def run_retention_job() -> List[int]:
    """Tüm belgeleri tarar, silinebilenleri siler. Silinen ID'leri döndürür."""

    db = SessionLocal()
    silinen_ids: List[int] = []

    try:
        docs = db.query(ProfessionalDocument).all()
        for doc in docs:
            if is_eligible_for_deletion(db, doc):
                delete_file(doc.file_path)
                db.delete(doc)
                silinen_ids.append(doc.id)
        db.commit()
    finally:
        db.close()

    return silinen_ids
