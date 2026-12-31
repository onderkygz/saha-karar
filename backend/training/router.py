"""30 günlük Beta geri bildirim ve KVKK uyumlu eğitim havuzu API rotaları."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth.dependencies import get_current_active_user, require_professional_document_approved, require_role
from db.database import get_db
from db.models import AuditLog, BetaFeedback, Consent, TrainingSample, User

router = APIRouter(tags=["beta-training"])


class BetaFeedbackRequest(BaseModel):
    category: str = Field(default="bug", pattern="^(bug|ux|accuracy|feature)$")
    page: str = Field(default="dashboard", max_length=128)
    message: str = Field(..., min_length=3, max_length=2000)


class CurateSampleRequest(BaseModel):
    tier: str = Field(..., pattern="^(gold|silver|quarantine)$")
    status: str = Field(..., pattern="^(approved|rejected)$")
    ground_truth: Optional[Dict[str, Any]] = None


def _require_expert_or_admin(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> User:
    if current_user.role == "admin":
        return current_user
    if current_user.role == "eksper":
        require_professional_document_approved(current_user=current_user, db=db)
        return current_user
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Eğitim havuzu erişimi yalnız admin veya belge onaylı eksper rolüne açıktır.",
    )


def _deterministic_split(sample_uuid: str) -> str:
    bucket = int(hashlib.sha256(sample_uuid.encode("utf-8")).hexdigest()[:8], 16) % 100
    if bucket < 80:
        return "train"
    if bucket < 90:
        return "val"
    return "test"


@router.post("/api/v1/beta/feedback", status_code=status.HTTP_201_CREATED)
def submit_beta_feedback(
    req: BetaFeedbackRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """30 günlük Beta programı için kullanıcı hata/öneri bildirimi kaydeder."""
    fb = BetaFeedback(
        user_id=current_user.id,
        category=req.category,
        page=req.page,
        message=req.message.strip(),
        created_at=datetime.now(timezone.utc),
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {"id": fb.id, "recorded": True, "category": fb.category}


@router.get("/api/v1/training/stats")
def get_training_stats(
    _actor: User = Depends(_require_expert_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Eğitim havuzu dağılım istatistikleri (kişisel veri içermez)."""
    rows = db.query(TrainingSample).all()
    by_status: Dict[str, int] = {}
    by_tier: Dict[str, int] = {}
    by_photo_type: Dict[str, int] = {}
    for r in rows:
        by_status[r.status] = by_status.get(r.status, 0) + 1
        by_tier[r.tier] = by_tier.get(r.tier, 0) + 1
        by_photo_type[r.photo_type] = by_photo_type.get(r.photo_type, 0) + 1
    return {
        "total": len(rows),
        "by_status": by_status,
        "by_tier": by_tier,
        "by_photo_type": by_photo_type,
    }


@router.get("/api/v1/training/candidates")
def list_training_candidates(
    _actor: User = Depends(_require_expert_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Active Learning için aday örnekleri döner (email/adres/user_id sızdırılmaz)."""
    rows = (
        db.query(TrainingSample)
        .filter(TrainingSample.status == "candidate")
        .order_by(TrainingSample.id.desc())
        .limit(100)
        .all()
    )
    items = [
        {
            "id": r.id,
            "sample_uuid": r.sample_uuid,
            "photo_type": r.photo_type,
            "facility_class": r.facility_class,
            "earthing_system": r.earthing_system,
            "tier": r.tier,
            "clean_sha256": r.clean_sha256,
            "phash": r.phash,
            "has_hitl_diff": bool(r.hitl_diff_json),
            "status": r.status,
        }
        for r in rows
    ]
    # HITL ayrışması olan örnekler en üstte
    items.sort(key=lambda x: (0 if x["has_hitl_diff"] else 1, -x["id"]))
    return {"candidates": items, "count": len(items)}


@router.post("/api/v1/training/curate/{sample_id}")
def curate_training_sample(
    sample_id: int,
    req: CurateSampleRequest,
    actor: User = Depends(_require_expert_or_admin),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Aday örneği Altın/Gümüş/Karantina olarak sınıflandırıp onaylar veya reddeder."""
    sample = db.get(TrainingSample, sample_id)
    if sample is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Eğitim örneği bulunamadı.")
    if sample.status == "revoked":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Kullanıcı rızasını geri aldığı için örnek işlenemez.")

    old_state = {"tier": sample.tier, "status": sample.status}
    sample.tier = req.tier
    sample.status = req.status
    sample.curator_user_id = actor.id
    if req.ground_truth is not None:
        sample.ground_truth_json = json.dumps(req.ground_truth, ensure_ascii=False)

    audit = AuditLog(
        user_id=actor.id,
        action="training_curate",
        target_table="training_samples",
        target_id=sample.sample_uuid,
        old_values_json=json.dumps(old_state, ensure_ascii=False),
        new_values_json=json.dumps({"tier": sample.tier, "status": sample.status}, ensure_ascii=False),
        created_at=datetime.now(timezone.utc),
    )
    db.add(audit)
    db.commit()
    return {
        "id": sample.id,
        "sample_uuid": sample.sample_uuid,
        "tier": sample.tier,
        "status": sample.status,
    }


@router.post("/api/v1/training/export", dependencies=[Depends(require_role(["admin"]))])
def export_training_dataset(
    dataset_version: str = "curated_v1",
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Rızası hâlâ aktif ve onaylı örnekleri PII'siz 80/10/10 deterministik split ile dışa aktarır."""
    approved = (
        db.query(TrainingSample)
        .filter(TrainingSample.status == "approved", TrainingSample.tier.in_(["gold", "silver"]))
        .all()
    )
    active_consent_user_ids = {
        c.user_id
        for c in db.query(Consent)
        .filter(Consent.consent_type == "ai_training_anonymized", Consent.revoked_at.is_(None))
        .all()
    }

    records: List[Dict[str, Any]] = []
    split_counts = {"train": 0, "val": 0, "test": 0}
    for s in approved:
        # Eğer kullanıcı bağı hâlâ varsa aktif rızayı tekrar doğrula
        if s.user_id is not None and s.user_id not in active_consent_user_ids:
            continue
        split = _deterministic_split(s.sample_uuid)
        split_counts[split] += 1
        records.append(
            {
                "sample_uuid": s.sample_uuid,
                "split": split,
                "tier": s.tier,
                "weight": 1.0 if s.tier == "gold" else 0.5,
                "photo_type": s.photo_type,
                "facility_class": s.facility_class,
                "earthing_system": s.earthing_system,
                "clean_object_key": s.clean_object_key,
                "clean_sha256": s.clean_sha256,
                "ground_truth": json.loads(s.ground_truth_json) if s.ground_truth_json else None,
                "dataset_version": dataset_version,
            }
        )
        s.dataset_version = dataset_version

    db.commit()
    return {
        "dataset_version": dataset_version,
        "exported_count": len(records),
        "split_counts": split_counts,
        "records": records,
    }
