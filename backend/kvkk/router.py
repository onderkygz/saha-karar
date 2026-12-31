"""KVKK API uçları (F1 adım 13)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from auth.dependencies import get_current_active_user
from db.database import get_db
from db.models import User, Consent, Subscription, ProfessionalDocument, Session as DbSession, Report, AuditLog, TrainingSample

router = APIRouter(prefix="/api/v1/kvkk", tags=["kvkk"])


class ConsentRequest(BaseModel):
    consent_type: str  # "aydinlatma" | "uzaklik" | "satis_sozlesmesi" | "uye_sozlesmesi"
    version: str


@router.post("/consents")
async def create_consent(
    req: ConsentRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """KVKK aydınlatma/açık rıza kaydı oluşturur."""

    consent = Consent(
        user_id=current_user.id,
        consent_type=req.consent_type,
        version=req.version,
        granted_at=datetime.now(timezone.utc),
    )
    db.add(consent)
    db.commit()
    db.refresh(consent)

    return {
        "consent_id": consent.id,
        "consent_type": consent.consent_type,
        "version": consent.version,
        "granted_at": consent.granted_at.isoformat(),
    }


@router.get("/consents")
async def list_my_consents(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Kullanıcının aktif rızalarını listeler."""
    rows = (
        db.query(Consent)
        .filter(Consent.user_id == current_user.id, Consent.revoked_at.is_(None))
        .all()
    )
    return {
        "consents": [
            {
                "consent_id": c.id,
                "consent_type": c.consent_type,
                "version": c.version,
                "granted_at": c.granted_at.isoformat() if c.granted_at else None,
            }
            for c in rows
        ],
        "ai_training_consent": any(c.consent_type == "ai_training_anonymized" for c in rows),
    }


@router.delete("/consents/{consent_type}")
async def revoke_consent(
    consent_type: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Açık rızayı geri alır; ai_training_anonymized ise aday eğitim örneklerini anında iptal eder."""
    now = datetime.now(timezone.utc)
    rows = (
        db.query(Consent)
        .filter(
            Consent.user_id == current_user.id,
            Consent.consent_type == consent_type,
            Consent.revoked_at.is_(None),
        )
        .all()
    )
    for c in rows:
        c.revoked_at = now

    revoked_samples = 0
    if consent_type == "ai_training_anonymized":
        candidates = (
            db.query(TrainingSample)
            .filter(
                TrainingSample.user_id == current_user.id,
                TrainingSample.status == "candidate",
            )
            .all()
        )
        for sample in candidates:
            sample.status = "revoked"
            revoked_samples += 1

    db.commit()
    return {
        "consent_type": consent_type,
        "revoked_count": len(rows),
        "revoked_training_candidates": revoked_samples,
        "revoked_at": now.isoformat(),
    }


@router.get("/me/export")
async def export_my_data(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Kullanıcının tüm verilerini JSON olarak dışa aktarır."""

    # Kullanıcı bilgileri
    user_data = {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "is_verified": current_user.is_verified,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
    }

    # Abonelikler
    subs = db.query(Subscription).filter(Subscription.user_id == current_user.id).all()
    subscription_data = [
        {
            "id": s.id,
            "plan_id": s.plan_id,
            "status": s.status,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "ended_at": s.ended_at.isoformat() if s.ended_at else None,
        }
        for s in subs
    ]

    # Belgeler
    docs = db.query(ProfessionalDocument).filter(ProfessionalDocument.user_id == current_user.id).all()
    document_data = [
        {
            "id": d.id,
            "document_type": d.document_type,
            "status": d.status,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in docs
    ]

    # Consents
    consents = db.query(Consent).filter(Consent.user_id == current_user.id).all()
    consent_data = [
        {
            "id": c.id,
            "consent_type": c.consent_type,
            "version": c.version,
            "granted_at": c.granted_at.isoformat() if c.granted_at else None,
            "revoked_at": c.revoked_at.isoformat() if c.revoked_at else None,
        }
        for c in consents
    ]

    return {
        "user": user_data,
        "subscriptions": subscription_data,
        "professional_documents": document_data,
        "consents": consent_data,
        "exported_at": datetime.now(timezone.utc).isoformat(),
    }


@router.delete("/me")
async def soft_delete_my_account(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Yumuşak silme: hesap pasife alınır, veriler 30 gün sonra kalıcı silinir."""

    current_user.is_active = False
    db.commit()

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="kvkk_soft_delete",
        target_table="users",
        target_id=str(current_user.id),
        created_at=datetime.now(timezone.utc),
    )
    db.add(audit)
    db.commit()

    return {
        "message": "Hesabın yumuşak şekilde silindi. Verilerin 30 gün içinde kalıcı olarak silinecek.",
        "deleted_at": datetime.now(timezone.utc).isoformat(),
    }
