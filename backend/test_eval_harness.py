import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from eval import run_k2_eval as k2
from eval.export_hitl_dataset import deterministic_group_split, export_hitl_records, strip_pii_keys
from db.models import AuditLog, Base, Consent, TrainingSample

MANIFEST = k2.ROOT / "eval/golden_manifest.json"


def test_manifest():
    rows = json.loads(MANIFEST.read_text())
    assert len(rows) == len({r["id"] for r in rows}) == len({r["filename"] for r in rows}) == 9
    stok_dir = k2.ROOT / "STOK GORSEL"
    for row in rows:
        assert k2.validate_manifest_entry(row)
        assert row["annotation_required"] and set(row["expected_k2"].values()) == {None}
        assert row["facility_class"] == "konut" and row["earthing_system"] == "TT"
        if stok_dir.is_dir():
            assert (stok_dir / row["filename"]).is_file()
    for change in ({"filename": "../bad"}, {"expected_k2": {}}, {"annotation_required": False}):
        assert not k2.validate_manifest_entry({**row, **change})


def test_metrics():
    expected = {"a": False, "b": [10, 20], "c": None}
    assert k2.compute_unreadable_ratio({"a": None, "b": "Unreadable", "c": False, "d": 0}) == .5
    assert k2.compute_unreadable_ratio({}) == 0
    assert k2.compute_field_metrics(expected, expected)["f1"] == 1
    partial = k2.compute_field_metrics(expected, {"a": False})
    assert partial["precision"] == 1 and partial["recall"] == .5
    assert partial["f1"] == pytest.approx(2 / 3)
    assert k2.compute_field_metrics(expected, {"a": True, "b": [10]})["f1"] == 0
    assert k2.compute_p95_latency_ms(list(range(20, 0, -1))) == 19
    assert k2.compute_p95_latency_ms([]) == 0


@pytest.fixture
def synthetic(monkeypatch):
    # Sanal dosyalar sayesinde stok görseller ve disk değişmez.
    template = json.loads(MANIFEST.read_text())[0]
    rows = [dict(template, id=name, filename=name) for name in ("ok", "small", "blur", "missing")]
    rows[0].update(status="annotated", annotation_required=False,
                   expected_k2={**template["expected_k2"], "rcd_present": False})
    images = {}
    sharp = Image.new("L", (900, 900))
    sharp.paste(Image.effect_noise((480, 480), 80))
    for key, image in (("ok", sharp),
                       ("small", Image.new("RGB", (80, 80))),
                       ("blur", Image.new("RGB", (900, 900)))):
        buf = io.BytesIO()
        image.save(buf, "PNG")
        images[key] = buf.getvalue()
    monkeypatch.setattr(Path, "read_text", lambda self, **kw: json.dumps(rows))
    monkeypatch.setattr(Path, "is_file", lambda self: self.name in images)
    monkeypatch.setattr(Path, "read_bytes", lambda self: images[self.name])
    monkeypatch.setattr(k2, "analyze_photo_with_nvidia", lambda *a: pytest.fail("API çağrısı"))
    return rows


def test_dry(synthetic):
    report = k2.run_dry_eval("manifest", "virtual")
    assert report["total"] == 4 and report["accepted"] == 1 and report["rejected"] == 3
    assert report["rejection_reasons"] == {"low_resolution": 1, "blurry": 1, "missing_file": 1}
    assert 0 < report["avg_ocr_b64_bytes"] < report["avg_clean_b64_bytes"]
    assert report["avg_edge_std"] > 10


def test_live_stub(synthetic, monkeypatch, capsys):
    async def fake(url, directive, digest, name):
        assert directive["json_template_to_submit"]["rcd_present"] is None
        return {"vision_payload": {"rcd_present": False}}

    monkeypatch.setattr(sys, "argv", ["eval", "--live"])
    monkeypatch.setattr(k2, "get_nvidia_config", lambda: dict(primary_configured=False, secondary_configured=False))
    with pytest.raises(SystemExit) as err:
        k2.main()
    assert err.value.code == 2
    monkeypatch.setattr(k2, "get_nvidia_config", lambda: dict(primary_configured=True))
    monkeypatch.setattr(k2, "analyze_photo_with_nvidia", fake)
    k2.main()
    report = json.loads(capsys.readouterr().out)
    assert report["json_valid_rate"] == 1 and report["unreadable_ratio"] == 7 / 8
    assert report["field_metrics"]["rcd_present"]["f1"] == 1


def test_export():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        for user in (1, 2):
            session.add(Consent(user_id=user, consent_type="ai_training_anonymized", version="v1",
                                revoked_at=datetime.now(timezone.utc) if user == 2 else None))
        private = dict(email="private@example.org", address="private", user_id=1,
                       ip_address="127.0.0.1", curator_user_id=3, path="/private/image.jpg")
        assert strip_pii_keys({"nested": [private]}) == {"nested": [{}]}
        group = "0000000000000000"
        for uid, user, status, tier, phash in [
            ("a", 1, "approved", "gold", group),
            ("b", None, "approved", "silver", group),
            ("c", None, "approved", "gold", "000000000000003f"),
            ("d", 1, "candidate", "gold", group),
            ("e", 2, "approved", "gold", group),
            ("f", 1, "rejected", "gold", group),
            ("g", 1, "approved", "quarantine", group),
            ("h", 3, "approved", "silver", group),
            ("i", None, "approved", "silver", ""),
        ]:
            session.add(TrainingSample(sample_uuid=uid, user_id=user, status=status, tier=tier,
                        phash=phash, clean_object_key="/private/image.jpg", clean_sha256="a"*64,
                        photo_type="pano_ic", curator_user_id=3,
                        ground_truth_json=json.dumps(dict(private, rcd_present=False, notes="private")),
                        ai_prediction_json=json.dumps({"main_breaker": "private@example.org"}),
                        hitl_diff_json=json.dumps({"nested": [private]})))
        for table, action in [("training_samples", "training_curate"), ("other", "reject"),
                              ("training_samples", "private@example.org")]:
            session.add(AuditLog(target_table=table, target_id="a", action=action,
                                 ip_address="127.0.0.1", new_values_json=json.dumps(private)))
        session.commit()
        records = export_hitl_records(session)
        assert records == export_hitl_records(session)
        assert [r["sample_uuid"] for r in records] == ["a", "b", "c", "i"]
        assert {r["split"] for r in records[:3]} == {deterministic_group_split(group)}
        assert records[-1]["split"] == deterministic_group_split("i")
        assert records[0]["ground_truth"] == {"rcd_present": False}
        assert records[0]["hitl_audit_count"] == 2
        assert records[0]["audit_actions"] == ["training_curate", "other"]
        assert records[1]["hitl_audit_count"] == 0
        for token in (*private, "private", "127.0.0.1", "clean_object_key"):
            assert token not in json.dumps(records)
        gold = export_hitl_records(session, allowed_tiers=("gold",), group_by="sample_uuid")
        assert [r["split"] for r in gold] == [deterministic_group_split(k) for k in ("a", "c")]
