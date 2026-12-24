"""Regression tests for evidence validation, session-scoped reports and concurrent writes."""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import app as app_module  # noqa: E402
from decision_engine import evaluate_session  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


def _clean_vision() -> dict:
    return {
        "rcd_30ma_type": "type_a",
        "active_fuse_count": 8,
        "neutral_bar_blue_wire_count": 8,
        "earth_bar_populated": "yes",
        "panel_labels_missing": "no",
        "loose_sockets_visible": "no",
        "thermal_damage": "no",
        "loose_connection": "no",
        "inverter_or_pulsed_load_evidence": "no",
        "column_cable_visible": "6mm2",
        "rcd_300ma_visible": "no",
    }


def _session_context() -> dict:
    return {
        "address": "Test Daire",
        "facility_class": "konut",
        "earthing_system": "TT",
        "installation_status": "mevcut_tesis",
        "supply_phase": "1F_230V",
        "single_meter_building": True,
    }


def _base_session(session_id: str) -> dict:
    return {
        "session_id": session_id,
        "created_at": "2026-12-23T00:00:00+00:00",
        "user_role": "eksper",
        "default_report_level": "L3",
        "client_platform": "web",
        "context": _session_context(),
        "location_gate": {
            "allowed": True,
            "location_stamp": "TEST_MODE_LOCATION_UNVERIFIED",
        },
        "vision": {},
        "measurements": {},
        "emergency_flags": {},
        "evidence_history": [],
        "last_evaluation": None,
    }


class TestMeasurementValidation(unittest.TestCase):
    def test_negative_earth_resistance_is_not_a_safe_decision(self) -> None:
        session = _base_session("TEST-NEGATIVE")
        session["vision"] = _clean_vision()
        session["measurements"] = {
            "earth_resistance_ohm": -1,
            "meger_insulation_mohm": 2.5,
            "rcd_test_result": "pass",
        }
        evaluation = evaluate_session(session)
        self.assertEqual(evaluation["decision_code"], "KARAR-4")
        self.assertEqual(evaluation["score"], None)
        self.assertTrue(evaluation.get("invalid_measurements"))

    def test_non_numeric_measurement_is_rejected(self) -> None:
        session = _base_session("TEST-STRING")
        session["vision"] = _clean_vision()
        session["measurements"] = {
            "earth_resistance_ohm": "abc",
            "meger_insulation_mohm": 2.5,
            "rcd_test_result": "pass",
        }
        evaluation = evaluate_session(session)
        self.assertEqual(evaluation["decision_code"], "KARAR-4")
        self.assertEqual(evaluation["score"], None)
        self.assertTrue(evaluation.get("invalid_measurements"))

    def test_valid_complete_measurements_still_pass(self) -> None:
        session = _base_session("TEST-VALID")
        session["vision"] = _clean_vision()
        session["measurements"] = {
            "earth_resistance_ohm": 1.8,
            "meger_insulation_mohm": 50.0,
            "rcd_test_result": "pass",
        }
        evaluation = evaluate_session(session)
        self.assertEqual(evaluation["decision_code"], "KARAR-1")
        self.assertEqual(evaluation["score"], 100)
        self.assertFalse(evaluation.get("invalid_measurements"))

    def test_emergency_veto_beats_invalid_measurement(self) -> None:
        session = _base_session("TEST-EMERGENCY")
        session["vision"] = _clean_vision()
        session["measurements"] = {"earth_resistance_ohm": -1}
        session["emergency_flags"] = {"active_shock_or_tingling": True}
        evaluation = evaluate_session(session)
        self.assertEqual(evaluation["decision_code"], "KARAR-5")
        self.assertEqual(evaluation["score"], 0)


class TestApiEvidenceValidation(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        original_db = app_module.SQLITE_PATH
        self.addCleanup(setattr, app_module, "SQLITE_PATH", original_db)
        app_module.SQLITE_PATH = Path(self.tmp.name) / "test.db"

    def _create(self) -> str:
        client = TestClient(app_module.app)
        res = client.post(
            "/api/v1/sessions",
            json={
                "address": "Test Daire",
                "user_role": "eksper",
                "facility_class": "konut",
                "earthing_system": "TT",
                "supply_phase": "1F_230V",
            },
        )
        self.assertEqual(res.status_code, 200, res.text)
        return res.json()["session_id"]

    def test_negative_measurement_returns_422(self) -> None:
        sid = self._create()
        client = TestClient(app_module.app)
        res = client.post(
            f"/api/v1/sessions/{sid}/evidence",
            json={
                "measurements": {
                    "earth_resistance_ohm": -1,
                    "meger_insulation_mohm": 2.5,
                    "rcd_test_result": "pass",
                }
            },
        )
        self.assertEqual(res.status_code, 422)
        self.assertEqual(res.json()["detail"]["code"], "INVALID_MEASUREMENT")

    def test_non_numeric_measurement_returns_422(self) -> None:
        sid = self._create()
        client = TestClient(app_module.app)
        res = client.post(
            f"/api/v1/sessions/{sid}/evidence",
            json={
                "measurements": {
                    "earth_resistance_ohm": "abc",
                    "meger_insulation_mohm": 2.5,
                    "rcd_test_result": "pass",
                }
            },
        )
        self.assertEqual(res.status_code, 422)
        self.assertEqual(res.json()["detail"]["code"], "INVALID_MEASUREMENT")

    def test_valid_measurement_still_accepted(self) -> None:
        sid = self._create()
        client = TestClient(app_module.app)
        res = client.post(
            f"/api/v1/sessions/{sid}/evidence",
            json={
                "measurements": {
                    "earth_resistance_ohm": 1.8,
                    "meger_insulation_mohm": 50.0,
                    "rcd_test_result": "pass",
                }
            },
        )
        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(res.json()["evaluation"]["decision_code"], "KARAR-1")


class TestConcurrentEvidenceWrites(unittest.TestCase):
    def test_vision_analysis_does_not_overwrite_later_k1_evidence(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        original_db = app_module.SQLITE_PATH
        self.addCleanup(setattr, app_module, "SQLITE_PATH", original_db)
        app_module.SQLITE_PATH = Path(tmp.name) / "test.db"

        sid = "TEST-CONCURRENT"
        app_module._save_session(sid, _base_session(sid))

        original_analyze = app_module.analyze_photo_with_nvidia

        async def slow_analyze(**kwargs):
            await asyncio.sleep(0.6)
            return {"vision_payload": _clean_vision(), "model": "test-vision"}

        app_module.analyze_photo_with_nvidia = slow_analyze
        self.addCleanup(setattr, app_module, "analyze_photo_with_nvidia", original_analyze)

        errors: list[Exception] = []

        def run_vision() -> None:
            try:
                asyncio.run(
                    app_module._run_vision_pipeline(
                        session_id=sid,
                        image_bytes=b"fake-image",
                        mime_type="image/jpeg",
                        filename="fake.jpg",
                        photo_type="pano",
                    )
                )
            except Exception as exc:  # pragma: no cover - failure surfaces in assertion
                errors.append(exc)

        vision_thread = threading.Thread(target=run_vision)
        vision_thread.start()
        time.sleep(0.15)

        from app import ManualEvidenceRequest

        app_module.submit_external_ai_evidence(
            sid,
            ManualEvidenceRequest(
                measurements={
                    "earth_resistance_ohm": 1.8,
                    "meger_insulation_mohm": 50.0,
                    "rcd_test_result": "pass",
                }
            ),
        )
        vision_thread.join(timeout=5)

        self.assertEqual(errors, [])
        saved = app_module._load_session(sid)
        self.assertTrue(saved["measurements"])
        self.assertEqual(saved["measurements"]["earth_resistance_ohm"], 1.8)
        self.assertTrue(saved["vision"])
        self.assertEqual(len(saved["evidence_history"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)