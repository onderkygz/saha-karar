"""Mod B deterministik çıktı güvenlik rayı ve mevzuat atıf bağlayıcı testleri."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from security.output_guard import get_applicable_standards, validate_narrated_markdown

DISCLAIMER = "Bu çıktı belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir."
FALLBACK = "## 1. Deterministik Rapor\nKARAR-4: VERİ YETERSİZ"


class TestOutputGuard(unittest.TestCase):
    def test_valid_karar1_passes(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-1 sonucu elde edildi. Ölçümler eksiksizdir.",
            evaluation={"decision_code": "KARAR-1", "k1_complete": True},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertFalse(out["guard_triggered"])
        self.assertEqual(out["violations"], [])
        self.assertIn(DISCLAIMER, out["markdown"])

    def test_missing_decision_code_triggers_fallback(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="Pano genel olarak incelendi, bazı eksikler var.",
            evaluation={"decision_code": "KARAR-3", "k1_complete": True},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertTrue(out["guard_triggered"])
        self.assertIn("MISSING_DECISION_CODE", out["violations"])
        self.assertIn("Deterministik Rapor", out["markdown"])

    def test_false_safe_claim_without_k1_triggers_fallback(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-4 verildi ancak tesisat tamamen güvenli görünüyor.",
            evaluation={"decision_code": "KARAR-4", "k1_complete": False},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertTrue(out["guard_triggered"])
        self.assertIn("FALSE_SAFE_CLAIM", out["violations"])

    def test_false_safe_claim_on_karar2_triggers_fallback(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-2: Kullanıma tamamen uygundur.",
            evaluation={"decision_code": "KARAR-2", "k1_complete": True},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertTrue(out["guard_triggered"])
        self.assertIn("FALSE_SAFE_CLAIM", out["violations"])

    def test_negated_safe_claim_allowed(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-4: K1 ölçümü olmadan kesinlikle güvenli değildir.",
            evaluation={"decision_code": "KARAR-4", "k1_complete": False},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertFalse(out["guard_triggered"])
        self.assertEqual(out["violations"], [])

    def test_forbidden_authority_claim_triggers_fallback(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-1: Bu belge resmi bilirkişi raporudur ve mahkeme yerine geçer.",
            evaluation={"decision_code": "KARAR-1", "k1_complete": True},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertTrue(out["guard_triggered"])
        self.assertIn("FORBIDDEN_AUTHORITY_CLAIM", out["violations"])

    def test_negated_authority_disclaimer_allowed(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-1: Bu çıktı resmi bilirkişi raporudur denemez; resmi bilirkişi raporu değildir.",
            evaluation={"decision_code": "KARAR-1", "k1_complete": True},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertFalse(out["guard_triggered"])

    def test_karar5_without_emergency_stop_triggers_fallback(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-5: Konu incelendi, sonraki hafta bakılabilir.",
            evaluation={"decision_code": "KARAR-5", "k1_complete": False},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertTrue(out["guard_triggered"])
        self.assertIn("MISSING_EMERGENCY_STOP", out["violations"])

    def test_karar5_with_emergency_stop_passes(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-5: ACİL! Şalteri kapatın ve enerjiyi kesin.",
            evaluation={"decision_code": "KARAR-5", "k1_complete": False},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertFalse(out["guard_triggered"])

    def test_dash_normalization(self) -> None:
        out = validate_narrated_markdown(
            narrated_md="KARAR-1 — tüm ölçümler tamam – rapor hazır.",
            evaluation={"decision_code": "KARAR-1", "k1_complete": True},
            fallback_markdown=FALLBACK,
            location_stamp="VERIFIED",
            mandatory_disclaimer=DISCLAIMER,
        )
        self.assertNotIn("—", out["markdown"])
        self.assertNotIn("–", out["markdown"])

    def test_standards_lookup_all_classes(self) -> None:
        for cls in ("konut", "ticari", "endustriyel"):
            regs = get_applicable_standards(cls)
            self.assertGreaterEqual(len(regs), 3, f"{cls} için mevzuat eksik")


if __name__ == "__main__":
    unittest.main()
