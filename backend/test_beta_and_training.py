"""30 günlük Beta, KVKK rıza/iptal, eğitim görsel sanitizer, PII'siz export ve geocoding fallback testleri."""

from __future__ import annotations

import base64
import io
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app as backend_app
from auth.security import create_token_pair, hash_password
from db.base import Base
from db.database import get_db
from db.models import Consent, Plan, TrainingSample, User
from geocoding.router import _pick_photon_tr_feature
from nvidia_vision import prepare_ocr_data_url
from training.ingest import maybe_ingest_training_sample
from training.sanitizer import hamming_distance, sanitize_image_for_training


def _make_sharp_panel_jpeg(width: int = 1000, height: int = 800, with_exif: bool = True) -> bytes:
    """Keskin kenarlı test pano görseli (EXIF GPS etiketi eklenebilir)."""
    img = Image.new("RGB", (width, height), (235, 235, 235))
    draw = ImageDraw.Draw(img)
    for x in range(40, width - 40, 80):
        draw.rectangle([x, 120, x + 55, height - 120], fill=(35, 45, 55), outline=(220, 40, 30), width=4)
        draw.rectangle([x + 12, 220, x + 43, 320], fill=(245, 245, 245))
    buf = io.BytesIO()
    if with_exif:
        exif = Image.Exif()
        exif[0x010F] = "TestCameraMaker"
        exif[0x0110] = "TestModelX"
        img.save(buf, format="JPEG", quality=92, exif=exif.tobytes())
    else:
        img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


class TestTrainingSanitizer(unittest.TestCase):
    def test_strips_exif_and_computes_dhash(self) -> None:
        raw = _make_sharp_panel_jpeg(1000, 800, with_exif=True)
        res = sanitize_image_for_training(raw)
        self.assertTrue(res["accepted"])
        self.assertEqual(len(res["phash"]), 16)
        self.assertEqual(len(res["clean_sha256"]), 64)
        with Image.open(io.BytesIO(res["clean_bytes"])) as clean_img:
            self.assertEqual(len(clean_img.getexif()), 0)

    def test_rejects_low_resolution(self) -> None:
        raw = _make_sharp_panel_jpeg(500, 400, with_exif=False)
        res = sanitize_image_for_training(raw)
        self.assertFalse(res["accepted"])
        self.assertEqual(res["reason"], "LOW_RESOLUTION")

    def test_rejects_blurry_flat_image(self) -> None:
        img = Image.new("RGB", (900, 800), (128, 128, 128))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        res = sanitize_image_for_training(buf.getvalue())
        self.assertFalse(res["accepted"])
        self.assertEqual(res["reason"], "BLURRY")

    def test_hamming_distance_identical_zero(self) -> None:
        raw = _make_sharp_panel_jpeg(900, 800, with_exif=False)
        r1 = sanitize_image_for_training(raw)
        self.assertEqual(hamming_distance(r1["phash"], r1["phash"]), 0)

    def test_prepare_ocr_data_url_shrinks_large_image(self) -> None:
        raw = _make_sharp_panel_jpeg(2400, 1800, with_exif=True)
        big_url = "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")
        self.assertGreater(len(big_url.split(",", 1)[1]), 165_000)
        shrunk = prepare_ocr_data_url(big_url, max_b64_bytes=165_000)
        self.assertLessEqual(len(shrunk.split(",", 1)[1]), 165_000)


class TestGeocodingFallback(unittest.TestCase):
    def test_picks_turkey_feature_only(self) -> None:
        features = [
            {"properties": {"name": "Wrong", "countrycode": "DE"}, "geometry": {"coordinates": [13.4, 52.5]}},
            {"properties": {"name": "Kadıköy", "city": "İstanbul", "countrycode": "TR"}, "geometry": {"coordinates": [29.02, 40.99]}},
        ]
        picked = _pick_photon_tr_feature(features)
        self.assertIsNotNone(picked)
        self.assertAlmostEqual(picked["lat"], 40.99, places=2)
        self.assertIn("Kadıköy", picked["display_name"])


class TestBetaAndTrainingEndpoints(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_db = BACKEND_DIR / "data" / "_test_beta_training.db"
        if self.tmp_db.exists():
            self.tmp_db.unlink()
        self.engine = create_engine(f"sqlite:///{self.tmp_db}", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

        def override_get_db():
            db = self.SessionLocal()
            try:
                yield db
            finally:
                db.close()

        backend_app.app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(backend_app.app)

        db = self.SessionLocal()
        db.add(Plan(name="beta_30g", price_placeholder="Beta", trial_days=30, features_json='{"max_sessions":30}'))
        db.add(Plan(name="alici_deneme", price_placeholder="7g", trial_days=7, features_json='{"max_sessions":3}'))
        admin = User(email="admin@sahakarar.com", hashed_password=hash_password("AdminPass123!"), role="admin", is_active=True, is_verified=True)
        buyer = User(email="buyer@sahakarar.com", hashed_password=hash_password("BuyerPass123!"), role="alici", is_active=True, is_verified=True)
        db.add_all([admin, buyer])
        db.commit()
        self.admin_id = admin.id
        self.buyer_id = buyer.id
        db.close()

        self.admin_headers = {"Authorization": f"Bearer {create_token_pair(str(self.admin_id), 'admin@sahakarar.com', 'admin')['access_token']}"}
        self.buyer_headers = {"Authorization": f"Bearer {create_token_pair(str(self.buyer_id), 'buyer@sahakarar.com', 'alici')['access_token']}"}

    def tearDown(self) -> None:
        backend_app.app.dependency_overrides.clear()
        self.engine.dispose()
        if self.tmp_db.exists():
            self.tmp_db.unlink()

    def _ingest(self, db, raw, root):
        with patch("training.ingest.STORAGE_ROOT", Path(root)):
            return maybe_ingest_training_sample(
                raw, "pano", "konut", "TT", {"bulgu": "ölçüm"},
                self.buyer_headers["Authorization"], db,
            )

    def _grant_training_consent(self, db):
        db.add(Consent(user_id=self.buyer_id, consent_type="ai_training_anonymized", version="1.0"))
        db.commit()

    def test_ingest_without_consent_skips_sample(self) -> None:
        with TemporaryDirectory() as root, self.SessionLocal() as db:
            self.assertIsNone(self._ingest(db, _make_sharp_panel_jpeg(), root))
            self.assertEqual(db.query(TrainingSample).count(), 0)
            self.assertFalse(list(Path(root).rglob("*.jpg")))

    def test_ingest_with_consent_saves_candidate_without_exif(self) -> None:
        with TemporaryDirectory() as root, self.SessionLocal() as db:
            self._grant_training_consent(db)
            result = self._ingest(db, _make_sharp_panel_jpeg(with_exif=True), root)
            self.assertIsNotNone(result)
            sample = db.query(TrainingSample).one()
            self.assertEqual(sample.user_id, self.buyer_id)
            self.assertEqual((sample.status, sample.tier), ("candidate", "silver"))
            self.assertEqual(sample.clean_object_key, f"training_pool/raw_clean/{result['sample_uuid']}.jpg")
            with Image.open(Path(root) / sample.clean_object_key) as image:
                self.assertEqual(image.format, "JPEG")
                self.assertEqual(len(image.getexif()), 0)

    def test_ingest_dhash_skips_duplicate(self) -> None:
        with TemporaryDirectory() as root, self.SessionLocal() as db:
            self._grant_training_consent(db)
            raw = _make_sharp_panel_jpeg()
            self.assertIsNotNone(self._ingest(db, raw, root))
            self.assertIsNone(self._ingest(db, raw, root))
            self.assertEqual(db.query(TrainingSample).count(), 1)
            self.assertEqual(len(list(Path(root).rglob("*.jpg"))), 1)

    def test_register_assigns_beta_30g_and_me_reports_days(self) -> None:
        with patch.dict("os.environ", {"BETA_MODE": "true", "BETA_MAX_USERS": "50"}):
            resp = self.client.post("/api/v1/auth/register", json={"email": "newbeta@sahakarar.com", "password": "BetaUser123!"})
        self.assertEqual(resp.status_code, 201, resp.text)
        login = self.client.post("/api/v1/auth/login", json={"email": "newbeta@sahakarar.com", "password": "BetaUser123!"})
        self.assertEqual(login.status_code, 200)
        token = login.json()["access_token"]
        me = self.client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
        self.assertEqual(me["plan_code"], "beta_30g")
        self.assertEqual(me["beta_session_quota"], 30)
        self.assertGreaterEqual(me["beta_days_left"], 29)
        self.assertFalse(me["ai_training_consent"])

    def test_kvkk_opt_in_and_revoke_cancels_candidate(self) -> None:
        db = self.SessionLocal()
        sample = TrainingSample(
            sample_uuid="11111111-1111-1111-1111-111111111111",
            user_id=self.buyer_id,
            clean_object_key="training_pool/raw_clean/1.jpg",
            clean_sha256="a" * 64,
            phash="0" * 16,
            photo_type="pano",
            facility_class="konut",
            earthing_system="TT",
            tier="silver",
            status="candidate",
        )
        db.add(sample)
        db.commit()
        sample_id = sample.id
        db.close()

        g = self.client.post("/api/v1/kvkk/consents", headers=self.buyer_headers, json={"consent_type": "ai_training_anonymized", "version": "1.0"})
        self.assertEqual(g.status_code, 200)
        lst = self.client.get("/api/v1/kvkk/consents", headers=self.buyer_headers).json()
        self.assertTrue(lst["ai_training_consent"])

        rv = self.client.delete("/api/v1/kvkk/consents/ai_training_anonymized", headers=self.buyer_headers).json()
        self.assertEqual(rv["revoked_training_candidates"], 1)

        db = self.SessionLocal()
        reloaded = db.get(TrainingSample, sample_id)
        self.assertEqual(reloaded.status, "revoked")
        db.close()

    def test_training_rbac_curate_and_pii_free_export(self) -> None:
        # Alıcı erişemez
        denied = self.client.get("/api/v1/training/stats", headers=self.buyer_headers)
        self.assertEqual(denied.status_code, 403)

        db = self.SessionLocal()
        db.add(Consent(user_id=self.buyer_id, consent_type="ai_training_anonymized", version="1.0"))
        sample = TrainingSample(
            sample_uuid="22222222-2222-2222-2222-222222222222",
            user_id=self.buyer_id,
            clean_object_key="training_pool/raw_clean/2.jpg",
            clean_sha256="b" * 64,
            phash="f" * 16,
            photo_type="pano",
            facility_class="konut",
            earthing_system="TT",
            tier="silver",
            status="candidate",
        )
        db.add(sample)
        db.commit()
        sid = sample.id
        db.close()

        cur = self.client.post(
            f"/api/v1/training/curate/{sid}",
            headers=self.admin_headers,
            json={"tier": "gold", "status": "approved", "ground_truth": {"rcd_30ma_type": "A"}},
        )
        self.assertEqual(cur.status_code, 200)
        exp = self.client.post("/api/v1/training/export?dataset_version=curated_v1", headers=self.admin_headers).json()
        self.assertEqual(exp["exported_count"], 1)
        rec = exp["records"][0]
        self.assertNotIn("user_id", rec)
        self.assertNotIn("email", rec)
        self.assertNotIn("address", rec)
        self.assertEqual(rec["weight"], 1.0)

    def test_beta_feedback_submission(self) -> None:
        resp = self.client.post(
            "/api/v1/beta/feedback",
            headers=self.buyer_headers,
            json={"category": "accuracy", "page": "new-inspection", "message": "RCD etiketi okunmadı"},
        )
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(resp.json()["recorded"])


if __name__ == "__main__":
    unittest.main()
