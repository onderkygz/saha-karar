"""Eksper onay kuyruğu API uçları (F1 adım 11). Yalnız belge onaylı 'eksper' rolü erişebilir."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from auth.dependencies import get_current_active_user, require_role, require_professional_document_approved
from db.database import get_db
from db.models import User, Session as DbSession, AuditLog

router = APIRouter(prefix="/api/v1/review", tags=["review"])


class ReviewDecisionRequest(BaseModel):
    session_id: str
    decision: str  # "onayla" | "duzelt" | "reddet"
    gerekce: Optional[str] = None
    corrected_evaluation: Optional[Dict[str, Any]] = None


class HitlDecisionRequest(BaseModel):
    """F-A3: AI Önerisi (K2) insan kararı — HITL 5. kural audit_log kaydı."""
    session_id: str
    finding_key: str
    decision: str  # "onayla" | "duzelt" | "reddet"
    old_value: Optional[str] = None
    new_value: Optional[str] = None


@router.post("/hitl")
def record_hitl_decision(
    req: HitlDecisionRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """HITL insan kararını audit_log'a yazar (eski->yeni izi ile)."""
    if req.decision not in ("onayla", "duzelt", "reddet"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Geçersiz HITL kararı.")

    audit = AuditLog(
        user_id=current_user.id,
        action=f"hitl_{req.decision}",
        target_table="sessions",
        target_id=req.session_id,
        old_values_json={"finding_key": req.finding_key, "old_value": req.old_value},
        new_values_json={"decision": req.decision, "new_value": req.new_value},
        created_at=datetime.now(timezone.utc),
    )
    db.add(audit)
    db.commit()
    return {"recorded": True, "session_id": req.session_id, "finding_key": req.finding_key}


@router.get("/queue", dependencies=[Depends(require_role(["eksper"])), Depends(require_professional_document_approved)])
def get_review_queue(
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """İnceleme bekleyen oturumların listesi (yalnız belge onaylı eksper)."""

    # Değerlendirilmiş ama henüz eksper onayı almamış oturumlar
    sessions = (
        db.query(DbSession)
        .filter(DbSession.data_json.contains('"last_evaluation"'))
        .order_by(DbSession.updated_at.desc())
        .limit(50)
        .all()
    )

    return [
        {
            "session_id": s.id,
            "created_at": s.created_at,
            "updated_at": s.updated_at,
        }
        for s in sessions
    ]


@router.post("/decide", dependencies=[Depends(require_role(["eksper"])), Depends(require_professional_document_approved)])
def review_decision(
    req: ReviewDecisionRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Eksper onay/düzelt/red kararı."""

    if req.decision not in ("onayla", "duzelt", "reddet"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Geçersiz karar. 'onayla', 'duzelt' veya 'reddet' olmalı.",
        )

    # Oturumu bul
    session = db.query(DbSession).filter(DbSession.id == req.session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oturum bulunamadı.")

    # Audit log'a yaz
    audit = AuditLog(
        user_id=current_user.id,
        action=f"review_{req.decision}",
        target_table="sessions",
        target_id=req.session_id,
        old_values_json=None,
        new_values_json=req.corrected_evaluation,
        created_at=datetime.now(timezone.utc),
    )
    db.add(audit)
    db.commit()

    return {
        "session_id": req.session_id,
        "decision": req.decision,
        "reviewed_by": current_user.id,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
    }
