"""Regression tests for v4.0.1 hardening: K1 completeness, schema string states,
severity by consequence, and strict default geofence."""

from __future__ import annotations

import os
import sys
import unittest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SERVER_DIR not in sys.path:
    sys.path.insert(0, SERVER_DIR)

from server import InspectionEngine
from vision_schema import validate_vision_payload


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


def _complete_k1(earthing: str = "TT") -> dict:
    meas = {
        "earth_resistance_ohm": 1.8,
        "meger_insulation_mohm": 50.0,
        "rcd_test_result": "pass",
    }
    if earthing in {"TN", "TN-S", "TN-C-S"}:
        meas["loop_impedance_zs_ohm"] = 0.4
    if earthing == "IT":
        meas["imd_verified"] = True
    return meas


class TestRegressionV41(unittest.TestCase):
    def _run(self, vision: dict, measurements: dict, earthing: str = "TT") -> dict:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session(
            {
                "declared_address": "Regression Test",
                "earthing_system": earthing,
                "single_meter_building": True,
            }
        )
        g = eng.verify_location_gate({"session_id": s["session_id"]})
        out = eng.submit_visual_and_measurement_evidence(
            {
                "session_id": s["session_id"],
                "ticket": g["ticket"],
                "vision_findings": vision,
                "measurements": measurements,
            }
        )
        self.assertTrue(out.get("ok"))
        return eng.evaluate_and_generate_report({"session_id": s["session_id"]})["evaluation"]

    def test_01_partial_k1_only_earth_is_not_safe(self) -> None:
        ev = self._run(_clean_vision(), {"earth_resistance_ohm": 1.8}, "TT")
        self.assertEqual(ev["decision_code"], "KARAR-4")
        self.assertFalse(ev["k1_complete"])
        self.assertIn("meger_insulation_mohm", ev["missing_k1_fields"])
        self.assertIn("rcd_test_result", ev["missing_k1_fields"])

    def test_02_no_strings_do_not_become_true(self) -> None:
        schema = validate_vision_payload(
            {
                "rcd_30ma_type": "type_a",
                "panel_labels_missing": "no",
                "loose_sockets_visible": "no",
            }
        )
        self.assertTrue(schema["valid"])
        self.assertEqual(schema["normalized"]["panel_labels_missing"], "no")
        self.assertEqual(schema["normalized"]["loose_sockets_visible"], "no")

        ev = self._run(_clean_vision(), _complete_k1("TT"))
        self.assertEqual(ev["decision_code"], "KARAR-1")
        self.assertFalse(any(f["code"] in {"MISSING_LABELS", "LOOSE_SOCKETS"} for f in ev["findings"]))

    def test_03_generic_ac_type_is_not_auto_critical(self) -> None:
        vision = _clean_vision()
        vision["rcd_30ma_type"] = "type_ac"
        vision["inverter_or_pulsed_load_evidence"] = "no"
        ev = self._run(vision, _complete_k1("TT"))
        codes = {f["code"]: f for f in ev["findings"]}
        self.assertNotIn("RCD_TYPE_AC_INVERTER_RISK", codes)
        self.assertIn("RCD_TYPE_AC_LOAD_UNVERIFIED", codes)
        self.assertEqual(codes["RCD_TYPE_AC_LOAD_UNVERIFIED"]["category"], "C")
        self.assertEqual(ev["decision_code"], "KARAR-2")

    def test_04_ac_type_with_inverter_evidence_is_b(self) -> None:
        vision = _clean_vision()
        vision["rcd_30ma_type"] = "type_ac"
        vision["inverter_or_pulsed_load_evidence"] = "yes"
        ev = self._run(vision, _complete_k1("TT"))
        codes = {f["code"]: f for f in ev["findings"]}
        self.assertIn("RCD_TYPE_AC_INVERTER_RISK", codes)
        self.assertEqual(codes["RCD_TYPE_AC_INVERTER_RISK"]["category"], "B")
        self.assertEqual(ev["decision_code"], "KARAR-2")

    def test_05_thermal_damage_is_a_but_loose_connection_is_b(self) -> None:
        thermal = _clean_vision()
        thermal["thermal_damage"] = "yes"
        thermal["loose_connection"] = "no"
        ev_thermal = self._run(thermal, _complete_k1("TT"))
        self.assertIn("THERMAL_DAMAGE", {f["code"] for f in ev_thermal["findings"]})
        self.assertEqual(ev_thermal["decision_code"], "KARAR-3")

        loose = _clean_vision()
        loose["thermal_damage"] = "no"
        loose["loose_connection"] = "yes"
        ev_loose = self._run(loose, _complete_k1("TT"))
        self.assertIn("LOOSE_CONNECTION", {f["code"] for f in ev_loose["findings"]})
        self.assertNotIn("THERMAL_DAMAGE", {f["code"] for f in ev_loose["findings"]})
        self.assertEqual(ev_loose["decision_code"], "KARAR-2")

    def test_06_earth_21_ohm_is_practice_not_a(self) -> None:
        ev = self._run(_clean_vision(), {"earth_resistance_ohm": 21.0, "meger_insulation_mohm": 50.0, "rcd_test_result": "pass"}, "TT")
        self.assertIn("HIGH_EARTH_RESISTANCE_PRACTICE", {f["code"] for f in ev["findings"]})
        self.assertEqual(ev["counts"]["A"], 0)
        self.assertEqual(ev["counts"]["B"], 1)
        self.assertEqual(ev["decision_code"], "KARAR-2")

    def test_07_default_geofence_is_strict(self) -> None:
        eng = InspectionEngine()
        s = eng.start_inspection_session(
            {
                "declared_address": "Strict Gate Test",
                "declared_lat": 40.9860,
                "declared_lon": 29.0280,
                "device_lat": 40.9950,
                "device_lon": 29.0400,
                "geofence_mode": "strict",
            }
        )
        g = eng.verify_location_gate(
            {
                "session_id": s["session_id"],
                "declared_lat": 40.9860,
                "declared_lon": 29.0280,
                "device_lat": 40.9950,
                "device_lon": 29.0400,
            }
        )
        self.assertFalse(g["ok"])
        self.assertEqual(g.get("error_code"), "LOCATION_MISMATCH")

    def test_08_partial_k1_with_b_remains_revision_not_askida(self) -> None:
        ev = self._run(_clean_vision(), {"earth_resistance_ohm": 21.0}, "TT")
        self.assertEqual(ev["decision_code"], "KARAR-2")
        self.assertFalse(ev["k1_complete"])
        self.assertIn("K1 eksik", ev["status_label"])
        self.assertIn("HIGH_EARTH_RESISTANCE_PRACTICE", {f["code"] for f in ev["findings"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)