"""Rızalı görselleri ana analizden bağımsız olarak eğitim havuzuna alır."""

from __future__ import annotations

import json
from contextlib import suppress
from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from auth.security import decode_token
from db.models import Consent, TrainingSample
from training.sanitizer import hamming_distance, sanitize_image_for_training

STORAGE_ROOT = Path(__file__).resolve().parents[1] / "storage"


def maybe_ingest_training_sample(
    raw_bytes: bytes,
    photo_type: str,
    facility_class: str,
    earthing_system: str,
    ai_prediction: dict | None,
    auth_header: str | None,
    db: Session,
) -> dict | None:
    created_path = None
    try:
        scheme, _, token = (auth_header or "").partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            return None
        claims = decode_token(token.strip())
        if claims.get("type") != "access":
            return None
        user_id = int(claims["sub"])
        consent = db.query(Consent).filter(
            Consent.user_id == user_id,
            Consent.consent_type == "ai_training_anonymized",
            Consent.revoked_at.is_(None),
        )
        if consent.first() is None:
            return None

        clean = sanitize_image_for_training(raw_bytes)
        if not clean["accepted"]:
            return None
        phash = clean["phash"]
        hashes = db.query(TrainingSample.phash).filter(TrainingSample.status != "revoked")
        if any(hamming_distance(phash, existing) <= 6 for (existing,) in hashes.yield_per(500)):
            return None

        # Görsel işlenirken geri çekilen rızayı yazmadan önce tekrar kontrol et.
        if consent.with_for_update().first() is None:
            return None
        sample_uuid = str(uuid4())
        key = f"training_pool/raw_clean/{sample_uuid}.jpg"
        path = STORAGE_ROOT / key
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            created_path = path
            output.write(clean["clean_bytes"])

        db.add(TrainingSample(
            sample_uuid=sample_uuid,
            user_id=user_id,
            clean_object_key=key,
            clean_sha256=clean["clean_sha256"],
            phash=phash,
            photo_type=photo_type,
            facility_class=facility_class,
            earthing_system=earthing_system,
            tier="silver",
            status="candidate",
            ai_prediction_json=json.dumps(ai_prediction, ensure_ascii=False) if ai_prediction else None,
        ))
        db.commit()
        return {"sample_uuid": sample_uuid, "tier": "silver", "status": "candidate"}
    except Exception:
        with suppress(Exception):
            db.rollback()
        if created_path is not None:
            with suppress(OSError):
                created_path.unlink(missing_ok=True)
        return None
