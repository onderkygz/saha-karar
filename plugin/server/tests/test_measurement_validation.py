"""Regression tests for malformed K1 measurements in the MCP plugin."""

from __future__ import annotations

import os
import sys
import unittest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SERVER_DIR not in sys.path:
    sys.path.insert(0, SERVER_DIR)

from server import InspectionEngine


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


class TestMeasurementValidation(unittest.TestCase):
    def _session(self):
        eng = InspectionEngine(default_mode="test_bypass")
        session = eng.start_inspection_session(
            {"declared_address": "Test Daire", "earthing_system": "TT", "single_meter_building": True}
        )
        ticket = eng.verify_location_gate({"session_id": session["session_id"]})["ticket"]
        return eng, session["session_id"], ticket

    def test_negative_measurement_is_rejected_without_commit(self) -> None:
        eng, sid, ticket = self._session()
        result = eng.submit_visual_and_measurement_evidence(
            {
                "session_id": sid,
                "ticket": ticket,
                "measurements": {
                    "earth_resistance_ohm": -1,
                    "meger_insulation_mohm": 2.5,
                    "rcd_test_result": "pass",
                },
            }
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["error_code"], "INVALID_MEASUREMENT")
        self.assertIsNone(eng.sessions[sid]["measurements"])

    def test_non_numeric_measurement_is_rejected(self) -> None:
        eng, sid, ticket = self._session()
        result = eng.submit_visual_and_measurement_evidence(
            {
                "session_id": sid,
                "ticket": ticket,
                "measurements": {
                    "earth_resistance_ohm": "abc",
                    "meger_insulation_mohm": 2.5,
                    "rcd_test_result": "pass",
                },
            }
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["error_code"], "INVALID_MEASUREMENT")
        self.assertIsNone(eng.sessions[sid]["measurements"])

    def test_valid_measurement_still_accepted(self) -> None:
        eng, sid, ticket = self._session()
        result = eng.submit_visual_and_measurement_evidence(
            {
                "session_id": sid,
                "ticket": ticket,
                "vision_findings": _clean_vision(),
                "measurements": {
                    "earth_resistance_ohm": 1.8,
                    "meger_insulation_mohm": 50.0,
                    "rcd_test_result": "pass",
                },
            }
        )
        self.assertTrue(result["ok"], result)
        evaluation = eng.evaluate_and_generate_report({"session_id": sid})["evaluation"]
        self.assertEqual(evaluation["decision_code"], "KARAR-1")
        self.assertEqual(evaluation["score"], 100)


if __name__ == "__main__":
    unittest.main(verbosity=2)