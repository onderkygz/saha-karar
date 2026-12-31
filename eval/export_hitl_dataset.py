"""Onaylı HITL örneklerini salt okunur sorgularla JSON olarak dışa aktar."""
import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

from sqlalchemy import create_engine, or_, select
from sqlalchemy.orm import Session

BACKEND = str(Path(__file__).resolve().parents[1] / "backend")
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

from db.models import AuditLog, Consent, TrainingSample
from training.sanitizer import hamming_distance


def deterministic_group_split(group_key):
    bucket = int(hashlib.sha256(group_key.encode("utf-8")).hexdigest(), 16) % 100
    return "train" if bucket < 80 else "val" if bucket < 90 else "test"


def strip_pii_keys(obj):
    if isinstance(obj, dict):
        return {k: strip_pii_keys(v) for k, v in obj.items()
                if not re.search(r"email|address|userid|ipaddress|path|objectkey|filename|phone|name",
                                 re.sub("[^a-z]", "", k.lower()))}
    if isinstance(obj, list):
        return [strip_pii_keys(v) for v in obj]
    if isinstance(obj, str) and re.search(r"[@/\\]|(?:\d{1,3}\.){3}\d{1,3}", obj):
        return None
    return obj


def _labels(raw):
    # Serbest metin ve bilinmeyen anahtarlar açık uçlu kişisel veri taşıyabilir.
    try:
        obj = strip_pii_keys(json.loads(raw)) if raw else None
    except ValueError:
        return None
    if not isinstance(obj, dict):
        return None
    result = {}
    for key, value in obj.items():
        if key in ("rcd_present", "grounding_bar_visible", "burn_or_heat_marks"):
            if type(value) is bool:
                result[key] = value
        elif key in ("main_breaker", "rcd_rating_ma", "mcb_ratings"):
            values = value if key == "mcb_ratings" else [value]
            if isinstance(values, list) and all(re.fullmatch(r"[ABCDKZ]?\d{1,4}(?: ?m?A)?", str(v)) for v in values):
                result[key] = value
        elif key == "rcd_type" and value in ("AC", "A", "B", "F", "B+"):
            result[key] = value
        elif key == "cabling_condition" and value in ("good", "fair", "poor", "damaged", "normal", "iyi", "kötü"):
            result[key] = value
    return result


def _groups(samples):
    """Yakın dHash değerlerinin bağlı bileşenini en küçük özetle temsil et."""
    hashes = sorted({s.phash.lower() for s in samples if re.fullmatch("[a-fA-F0-9]{16}", s.phash or "")})
    parent = {h: h for h in hashes}

    def root(h):
        while parent[h] != h:
            parent[h] = parent[parent[h]]
            h = parent[h]
        return h

    # En çok altı bit değişirse yedi parçadan en az biri aynı kalır.
    buckets = defaultdict(list)
    for h in hashes:
        candidates = set()
        for shift in range(0, 63, 9):
            bucket = buckets[shift, (int(h, 16) >> shift) & 511]
            candidates.update(bucket)
            bucket.append(h)
        for other in candidates:
            if hamming_distance(h, other) <= 6:
                a, b = root(h), root(other)
                parent[max(a, b)] = min(a, b)
    return {h: root(h) for h in hashes}


def export_hitl_records(session, dataset_version="hitl_v1", allowed_tiers=("gold", "silver"), group_by="phash"):
    if group_by not in ("phash", "sample_uuid"):
        raise ValueError("Geçersiz gruplama")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,32}(?:\.\d+)*", dataset_version):
        raise ValueError("Geçersiz veri seti sürümü")
    if not allowed_tiers or not set(allowed_tiers) <= {"gold", "silver"}:
        raise ValueError("Yalnız gold ve silver kullanılabilir")

    active = select(Consent.id).where(
        Consent.user_id == TrainingSample.user_id,
        Consent.consent_type == "ai_training_anonymized",
        Consent.revoked_at.is_(None),
    ).exists()
    eligible = select(TrainingSample).where(
        TrainingSample.status == "approved", TrainingSample.tier.in_(allowed_tiers),
        or_(TrainingSample.user_id.is_(None), active),
    )
    samples = session.scalars(eligible.order_by(TrainingSample.sample_uuid)).all()
    actions = defaultdict(list)
    audit = select(AuditLog.target_id, AuditLog.action).where(
        AuditLog.target_table == "training_samples",
        AuditLog.target_id.in_(eligible.with_only_columns(TrainingSample.sample_uuid)),
    ).order_by(AuditLog.id)
    for target, action in session.execute(audit):
        safe = ("training_curate", "approve", "reject", "curate", "review", "update", "approved", "rejected")
        actions[target].append(action if action in safe else "other")

    groups = _groups(samples) if group_by == "phash" else {}
    records = []
    for sample in samples:
        uid = sample.sample_uuid
        phash = (sample.phash or "").strip().lower()
        key = groups.get(phash, phash) if group_by == "phash" and phash else uid
        record = {
            "dataset_version": dataset_version,
            "sample_uuid": uid if re.fullmatch(r"[a-zA-Z0-9_-]{1,36}", uid) else None,
            "tier": sample.tier,
            "split": deterministic_group_split(key),
            "ground_truth": _labels(sample.ground_truth_json),
            "ai_prediction": _labels(sample.ai_prediction_json),
            "hitl_diff": _labels(sample.hitl_diff_json),
            "hitl_audit_count": len(actions[uid]),
            "audit_actions": actions[uid],
        }
        for field, choices in {
            "photo_type": ("pano_ic", "pano_kapak", "sigorta_yakin", "pano", "priz", "topraklama"),
            "facility_class": ("konut", "ticari", "endustriyel"),
            "earthing_system": ("TT", "TN", "TN-S", "TN-C", "TN-C-S", "IT"),
        }.items():
            value = getattr(sample, field)
            record[field] = value if value in choices else None
        if re.fullmatch("[a-f0-9]{64}", sample.clean_sha256):
            record["clean_sha256"] = sample.clean_sha256
        records.append(strip_pii_keys(record))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-url", default=os.getenv("DATABASE_URL"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dataset-version", default="hitl_v1")
    parser.add_argument("--tiers", default="gold,silver")
    parser.add_argument("--group-by", choices=("phash", "sample_uuid"), default="phash")
    args = parser.parse_args()
    if not args.database_url:
        parser.error("--database-url veya DATABASE_URL gerekli")
    tiers = tuple(t.strip() for t in args.tiers.split(","))
    with Session(create_engine(args.database_url)) as session:
        records = export_hitl_records(session, args.dataset_version, tiers, args.group_by)
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(records, out, ensure_ascii=False, indent=2)
    print(f"{len(records)} kayıt aktarıldı.")


if __name__ == "__main__":
    main()
