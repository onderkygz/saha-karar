"""Automated unit, geofence, Red-Team, and MCP JSON-RPC 2.0 test suite."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SERVER_DIR not in sys.path:
    sys.path.insert(0, SERVER_DIR)

from server import InspectionEngine, handle_jsonrpc_message


class TestElektrikEkspertizPlugin(unittest.TestCase):
    def test_01_test_bypass_allows_vision_with_unverified_stamp(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session({"declared_address": "Kadıköy Test Daire 1"})
        g = eng.verify_location_gate({"session_id": s["session_id"]})
        self.assertTrue(g["ok"])
        self.assertEqual(g["location_stamp"], "TEST_MODE_LOCATION_UNVERIFIED")

        c = eng.get_vision_scan_contract({"session_id": s["session_id"], "ticket": g["ticket"]})
        self.assertTrue(c["ok"])
        self.assertEqual(c["vision_contract"]["evidence_tier"], "K2")

    def test_02_strict_mode_blocks_mismatched_location_and_vision_scan(self) -> None:
        eng = InspectionEngine(default_mode="strict")
        s = eng.start_inspection_session(
            {
                "declared_address": "Kadıköy Moda Cd. No:10",
                "declared_lat": 40.9860,
                "declared_lon": 29.0280,
                "geofence_mode": "strict",
            }
        )
        # ~500m away
        g = eng.verify_location_gate(
            {
                "session_id": s["session_id"],
                "device_lat": 40.9905,
                "device_lon": 29.0280,
                "radius_m": 100,
            }
        )
        self.assertFalse(g["ok"])
        self.assertEqual(g["error_code"], "LOCATION_MISMATCH")

        # Vision scan MUST be blocked
        c = eng.get_vision_scan_contract({"session_id": s["session_id"]})
        self.assertFalse(c["ok"])
        self.assertEqual(c["error_code"], "LOCATION_MISMATCH")

        sub = eng.submit_visual_and_measurement_evidence(
            {"session_id": s["session_id"], "vision_findings": {"rcd_30ma_type": "type_a"}}
        )
        self.assertFalse(sub["ok"])
        self.assertEqual(sub["error_code"], "LOCATION_MISMATCH")

    def test_03_strict_mode_allows_within_radius_and_enforces_ticket_ttl(self) -> None:
        eng = InspectionEngine(default_mode="strict")
        s = eng.start_inspection_session(
            {
                "declared_address": "Beşiktaş Test",
                "declared_lat": 41.0422,
                "declared_lon": 29.0067,
                "geofence_mode": "strict",
            }
        )
        t0 = 1700000000
        # ~22m away -> allowed
        g = eng.verify_location_gate(
            {
                "session_id": s["session_id"],
                "device_lat": 41.0424,
                "device_lon": 29.0067,
                "radius_m": 100,
                "now_ts": t0,
            }
        )
        self.assertTrue(g["ok"])
        self.assertEqual(g["location_stamp"], "FIELD_LOCATION_VERIFIED")

        # Valid inside 30 min window (basement check-in)
        c_ok = eng.get_vision_scan_contract(
            {"session_id": s["session_id"], "ticket": g["ticket"], "now_ts": t0 + 1200}
        )
        self.assertTrue(c_ok["ok"])

        # Expired after 31 minutes
        c_exp = eng.get_vision_scan_contract(
            {"session_id": s["session_id"], "ticket": g["ticket"], "now_ts": t0 + 1860}
        )
        self.assertFalse(c_exp["ok"])
        self.assertEqual(c_exp["error_code"], "TICKET_EXPIRED")

    def test_04_k4_only_verbal_claim_never_returns_guvenli(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session({"declared_address": "Sözlü Beyan Daire"})
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"]})
        self.assertEqual(out["evaluation"]["decision_code"], "KARAR-4")
        self.assertIsNone(out["evaluation"]["score"])

    def test_05_karar5_emergency_overrides_everything(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session({"declared_address": "Acil Çarpma Daire"})
        eng.submit_visual_and_measurement_evidence(
            {"session_id": s["session_id"], "emergency_flags": {"active_shock_or_tingling": True}}
        )
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"]})
        self.assertEqual(out["evaluation"]["decision_code"], "KARAR-5")
        self.assertEqual(out["evaluation"]["score"], 0)
        self.assertIn("ACİL CAN GÜVENLİĞİ", out["markdown_report"])

    def test_06_karar6_out_of_scope_referral(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session({"declared_address": "ATEX Depo", "out_of_scope_domain": "atex"})
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"]})
        self.assertEqual(out["evaluation"]["decision_code"], "KARAR-6")

    def test_07_bathroom_zone_60cm_triggers_cat_a_and_cap_45(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session({"declared_address": "Banyo Zon Test"})
        g = eng.verify_location_gate({"session_id": s["session_id"]})
        eng.submit_visual_and_measurement_evidence(
            {
                "session_id": s["session_id"],
                "ticket": g["ticket"],
                "vision_findings": {
                    "rcd_30ma_type": "type_a",
                    "bathroom_socket_within_60cm_zone": "yes",
                },
            }
        )
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"]})
        self.assertEqual(out["evaluation"]["decision_code"], "KARAR-3")
        self.assertLessEqual(out["evaluation"]["score"], 45)
        self.assertEqual(out["evaluation"]["counts"]["A"], 1)

    def test_08_tn_system_requires_zs_and_rcd_button_warning(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        s = eng.start_inspection_session(
            {
                "declared_address": "Özel Trafolu Site",
                "earthing_system": "TN-S",
                "high_power_appliance_kw": 7.4,
                "supply_phase": "1F_230V",
            }
        )
        g = eng.verify_location_gate({"session_id": s["session_id"]})
        eng.submit_visual_and_measurement_evidence(
            {
                "session_id": s["session_id"],
                "ticket": g["ticket"],
                "vision_findings": {"rcd_30ma_type": "type_a"},
                "measurements": {"earth_resistance_ohm": 3.0, "rcd_test_result": "button_only"},
            }
        )
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"], "report_level": "L3"})
        warnings_text = " ".join(out["evaluation"]["negative_rule_warnings"])
        self.assertIn("Zs", warnings_text)
        self.assertIn("mekanik T butonu", warnings_text)
        self.assertIn("7.4 kW", warnings_text)
        self.assertIn("## 7. Sonuç", out["markdown_report"])

    def test_09_shared_neutral_and_full_safe_case(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        # Full verified safe case (K1 + K2 clean)
        s = eng.start_inspection_session({"declared_address": "Sağlıklı Daire", "single_meter_building": True})
        g = eng.verify_location_gate({"session_id": s["session_id"]})
        eng.submit_visual_and_measurement_evidence(
            {
                "session_id": s["session_id"],
                "ticket": g["ticket"],
                "vision_findings": {
                    "rcd_30ma_type": "type_a",
                    "active_fuse_count": 14,
                    "neutral_bar_blue_wire_count": 14,
                    "earth_bar_populated": "yes",
                    "color_code_violation_ts_hd_308": "no",
                    "bathroom_socket_within_60cm_zone": "no",
                },
                "measurements": {
                    "earth_resistance_ohm": 1.8,
                    "meger_insulation_mohm": 50.0,
                    "rcd_test_result": "pass",
                },
            }
        )
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"]})
        self.assertEqual(out["evaluation"]["decision_code"], "KARAR-1")
        self.assertEqual(out["evaluation"]["score"], 100)

    def test_10_mcp_stdio_jsonrpc_handshake_and_tools_list(self) -> None:
        server_py = os.path.join(SERVER_DIR, "server.py")
        requests = [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
        ]
        proc = subprocess.run(
            [sys.executable, server_py],
            input="\n".join(requests) + "\n",
            text=True,
            capture_output=True,
            timeout=10,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "elektrik-ekspertiz")
        tool_names = [t["name"] for t in lines[1]["result"]["tools"]]
        self.assertEqual(
            tool_names,
            [
                "start_inspection_session",
                "verify_location_gate",
                "get_vision_scan_contract",
                "submit_visual_and_measurement_evidence",
                "evaluate_and_generate_report",
                "get_standards_reference",
            ],
        )

    def test_11_dynamic_directive_for_konut_ticari_endustriyel(self) -> None:
        eng = InspectionEngine(default_mode="test_bypass")
        # Industrial compensation / panel directive + swollen capacitor Kat A
        s = eng.start_inspection_session(
            {
                "declared_address": "OSB Fabrika Pano-1",
                "facility_class": "endustriyel",
                "earthing_system": "TN-S",
                "supply_phase": "3F_400V",
            }
        )
        g = eng.verify_location_gate({"session_id": s["session_id"]})
        c = eng.get_vision_scan_contract(
            {
                "session_id": s["session_id"],
                "ticket": g["ticket"],
                "photo_type": "endustriyel_pano_kompanzasyon",
            }
        )
        self.assertTrue(c["ok"])
        self.assertEqual(c["ai_directive"]["facility_class"], "endustriyel")
        self.assertEqual(c["ai_directive"]["min_breaker_ka"], 10.0)
        self.assertIn("capacitor_swollen_or_leaking", c["ai_directive"]["json_template_to_submit"])

        eng.submit_visual_and_measurement_evidence(
            {
                "session_id": s["session_id"],
                "ticket": g["ticket"],
                "vision_findings": {
                    "rcd_30ma_type": "type_a",
                    "capacitor_swollen_or_leaking": "yes",
                    "spd_fault_red_indicator": "yes",
                },
            }
        )
        out = eng.evaluate_and_generate_report({"session_id": s["session_id"]})
        self.assertEqual(out["evaluation"]["decision_code"], "KARAR-3")
        self.assertLessEqual(out["evaluation"]["score"], 45)
        self.assertEqual(out["evaluation"]["context_resolved"]["facility_class"], "endustriyel")


if __name__ == "__main__":
    unittest.main(verbosity=2)
