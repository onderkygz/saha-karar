"""Mesleki belge yönetimi API rotaları (F1).

Prefix: /api/v1/documents

Uçlar:
  POST   /upload                        : mesleki belge yükleme
  GET    /admin/queue                   : onay bekleyen belgeler (yalnız admin)
  GET    /admin/documents/{id}          : kısa ömürlü imzalı URL (yalnız admin)
  POST   /admin/documents/{id}/decision : onayla / red + gerekçe (yalnız admin)
  GET    /me/documents                  : kendi belgeleri
  DELETE /me/documents/{id}             : kendi belgesini sil
  GET    /download/{id}                 : imzalı URL çözümleyici (destek rotası)
"""

from __future__ import annotations

import hashlib
import hmac
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from auth.dependencies import get_current_active_user, require_role
from db.database import get_db
from db.models import ProfessionalDocument
from documents.service import (
    approve_document,
    delete_document,
    get_document_url,
    get_pending_documents,
    get_user_documents,
    upload_document,
)
from documents.storage import BACKEND_DIR, delete_file, get_signed_url

router = APIRouter(tags=["documents"])


def _doc_summary(doc: ProfessionalDocument) -> Dict[str, Any]:
    return {
        "id": doc.id,
        "user_id": doc.user_id,
        "document_type": doc.document_type,
        "file_path": doc.file_path,
        "sha256": doc.sha256,
        "status": doc.status,
        "rejection_reason": doc.rejection_reason,
        "admin_decision_at": (
            doc.admin_decision_at.isoformat() if doc.admin_decision_at else None
        ),
        "created_at": doc.created_at.isoformat() if doc.created_at else None,
    }


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload(
    file: UploadFile = File(...),
    document_type: str = Form(...),
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Mesleki belge yükler (JPEG/PNG/PDF, max 10 MB, MIME + doğrulama kontrolü)."""
    doc = upload_document(
        user=current_user,
        file=file,
        document_type=document_type,
        db=db,
    )
    return {
        "message": "Belge yüklendi ve onay kuyruğuna eklendi (beklemede).",
        "document": _doc_summary(doc),
    }


@router.get("/admin/queue")
def admin_queue(
    current_user = Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Onay bekleyen ('beklemede') belgelerin listesi (yalnız admin)."""
    docs = get_pending_documents(db)
    return {
        "count": len(docs),
        "documents": [_doc_summary(d) for d in docs],
    }


@router.get("/admin/documents/{doc_id}")
def admin_document_url(
    doc_id: int,
    current_user = Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Belge için kısa ömürlü imzalı görüntüleme URL'si (yalnız admin, 24 saat)."""
    url = get_document_url(doc_id, db)
    doc = db.get(ProfessionalDocument, doc_id)
    return {
        "id": doc.id,
        "document_type": doc.document_type,
        "status": doc.status,
        "signed_url": url,
        "expires_in_seconds": 86400,
    }


@router.post("/admin/documents/{doc_id}/decision")
def admin_decision(
    doc_id: int,
    decision: str = Form(...),
    rejection_reason: str = Form(None),
    current_user = Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Belgeyi onaylar veya reddeder (yalnız admin)."""
    if decision not in ("onayla", "red"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="decision 'onayla' veya 'red' olmalıdır.",
        )
    doc = approve_document(doc_id, current_user.id, decision, db)
    if decision == "red" and rejection_reason:
        doc.rejection_reason = rejection_reason
        db.commit()
        db.refresh(doc)
    return {
        "message": f"Belge {'onaylandı' if decision == 'onayla' else 'reddedildi'}.",
        "document": _doc_summary(doc),
    }


@router.get("/me/documents")
def my_documents(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Giriş yapmış kullanıcısına ait belgeleri listeler."""
    docs = get_user_documents(current_user, db)
    return {
        "count": len(docs),
        "documents": [_doc_summary(d) for d in docs],
    }


@router.delete("/me/documents/{doc_id}", status_code=status.HTTP_200_OK)
def delete_my_document(
    doc_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Kullanıcısına ait bir belgesini siler."""
    doc = db.get(ProfessionalDocument, doc_id)
    if doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Belge bulunamadı."
        )
    if doc.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu belgeyi silme yetkiniz yok.",
        )
    delete_document(doc_id, db)
    return {"message": "Belge silindi.", "id": doc_id}


@router.get("/download/{doc_id}")
def download_document(
    doc_id: int,
    exp: int = Query(..., description="İmza süresi (unix ts)"),
    sig: str = Query(..., description="HMAC-SHA256 imzası"),
    db: Session = Depends(get_db),
) -> FileResponse:
    """İmzalı URL üzerinden belge dosyasını sunar (kısa ömürlü)."""
    from documents.storage import SECRET_KEY

    message = f"{doc_id}:{exp}".encode("utf-8")
    expected = hmac.new(
        SECRET_KEY.encode("utf-8"), message, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected, sig):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Geçersiz imza."
        )
    if datetime.now(timezone.utc).timestamp() > exp:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Bağlantı süresi dolmuş."
        )

    doc = db.get(ProfessionalDocument, doc_id)
    if doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Belge bulunamadı."
        )
    path = BACKEND_DIR / doc.file_path
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Dosya dosya sisteminde yok."
        )
    return FileResponse(path, filename=path.name)
