"""Mesleki belge API uçları (F1 adım 5)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from auth.dependencies import (
    get_current_active_user,
    require_role,
    require_professional_document_approved,
)
from db.database import get_db
from db.models import User, ProfessionalDocument, Subscription

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

KABUL_EDILEN_FORMATLAR = {"image/jpeg", "image/png", "application/pdf"}
MAKS_BOYUT = 10 * 1024 * 1024  # 10 MB


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    document_type: str = Form(..., description="belge_tipi: eksper_uyelik | emlakci_sertifika | diger"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Mesleki belge yükler. Durum 'beklemede' olarak kaydedilir."""

    # Format kontrolü
    if file.content_type not in KABUL_EDILEN_FORMATLAR:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Desteklenmeyen dosya formatı. Kabul edilen: JPEG, JPG, PNG, PDF.",
        )

    # Boyut kontrolü
    content = await file.read()
    if len(content) > MAKS_BOYUT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dosya boyutu 10 MB'ı geçemez.",
        )

    from documents.storage import save_file

    file_path = save_file(content, file.filename or "belge.bin", current_user.id)

    import hashlib

    sha256 = hashlib.sha256(content).hexdigest()

    doc = ProfessionalDocument(
        user_id=current_user.id,
        document_type=document_type,
        file_path=file_path,
        sha256=sha256,
        status="beklemede",
        created_at=datetime.now(timezone.utc),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "document_id": doc.id,
        "status": doc.status,
        "message": "Belge yüklendi. Admin onayı bekleniyor.",
    }


@router.get("/admin/queue", dependencies=[Depends(require_role(["admin"]))])
def get_pending_documents(
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """Onay bekleyen mesleki belgelerin listesi (yalnız admin)."""

    docs = (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.status == "beklemede")
        .order_by(ProfessionalDocument.created_at.asc())
        .all()
    )

    return [
        {
            "document_id": d.id,
            "user_id": d.user_id,
            "document_type": d.document_type,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in docs
    ]


@router.get("/admin/documents/{document_id}", dependencies=[Depends(require_role(["admin"]))])
def get_admin_document(
    document_id: int,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Belgeye kısa ömürlü imzalı URL ile erişim (yalnız admin)."""

    doc = db.query(ProfessionalDocument).filter(ProfessionalDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Belge bulunamadı.")

    from documents.storage import get_signed_url

    return {
        "document_id": doc.id,
        "download_url": get_signed_url(doc.file_path, expiry_seconds=86400),
        "status": doc.status,
    }


@router.post("/admin/documents/{document_id}/decision", dependencies=[Depends(require_role(["admin"]))])
def document_decision(
    document_id: int,
    decision: str = Form(..., description="onaylandi | reddedildi"),
    gerekce: Optional[str] = Form(None, description="Red olduğunda gerekçe"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Belge onay veya red kararı (yalnız admin)."""

    doc = db.query(ProfessionalDocument).filter(ProfessionalDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Belge bulunamadı.")

    if decision not in ("onaylandi", "reddedildi"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Geçersiz karar. 'onaylandi' veya 'reddedildi' olmalı.",
        )

    doc.status = decision
    doc.rejection_reason = gerekce if decision == "reddedildi" else None
    doc.admin_decision_at = datetime.now(timezone.utc)
    db.commit()

    # Onay sonrası üyelik durumunu güncelle
    if decision == "onaylandi":
        sub = db.query(Subscription).filter(Subscription.user_id == doc.user_id).first()
        if sub:
            sub.status = "pending_document"  # belge onaylandı, üyelik beklemede

    return {
        "document_id": doc.id,
        "status": doc.status,
        "message": f"Belge {decision} olarak işlendi.",
    }


@router.get("/me/documents", dependencies=[Depends(get_current_active_user)])
def get_my_documents(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """Kullanıcının kendi mesleki belgelerini listele."""

    docs = (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.user_id == current_user.id)
        .order_by(ProfessionalDocument.created_at.desc())
        .all()
    )

    return [
        {
            "document_id": d.id,
            "document_type": d.document_type,
            "status": d.status,
            "rejection_reason": d.rejection_reason,
            "created_at": d.created_at.isoformat() if d.created_at else None,
            "admin_decision_at": d.admin_decision_at.isoformat() if d.admin_decision_at else None,
        }
        for d in docs
    ]


@router.delete("/me/documents/{document_id}", dependencies=[Depends(get_current_active_user)])
def delete_my_document(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Kullanıcının kendi mesleki belgesini sil."""

    doc = (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.id == document_id, ProfessionalDocument.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Belge bulunamadı.")

    from documents.storage import delete_file

    delete_file(doc.file_path)
    db.delete(doc)
    db.commit()

    return {"message": "Belge silindi."}
