"""Mod B deterministik çıktı güvenlik rayı ve yapısal mevzuat atıf bağlayıcısı."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

STANDARDS_DB_PATH = Path(__file__).resolve().parents[2] / "engine" / "standards_db.json"

_FALSE_SAFE_PATTERNS = [
    r"\btamamen\s+g[uü]venli\b",
    r"\bkesinlikle\s+g[uü]venli\b",
    r"\btesisat\s+g[uü]venlidir\b",
    r"\bkullan[ıi]ma\s+tamamen\s+uygundur\b",
    r"\bhi[cç]bir\s+risk\s+yoktur\b",
]

_FORBIDDEN_AUTHORITY_PATTERNS = [
    r"\bresmi\s+bilirki[sş]i\s+raporudur\b",
    r"\bresmi\s+uygunluk\s+sertifikas[ıi]\b",
    r"\byasal\s+onay\s+belgesidir\b",
    r"\bmahkeme\s+yerine\s+ge[cç]er\b",
]

_EMERGENCY_STOP_RE = re.compile(
    r"(durdurun|enerjiyi\s+kes|şalteri\s+kapat|salteri\s+kapat|sigortay[ıi]\s+kapat|acil)",
    re.IGNORECASE,
)


def _normalize_dashes(text: str) -> str:
    return (text or "").replace(" — ", ": ").replace("—", ", ").replace("–", "-")


def _has_negated_context(text: str, start: int, end: int) -> bool:
    window = text[max(0, start - 24) : min(len(text), end + 32)].lower()
    return any(tok in window for tok in ("değildir", "degildir", "denemez", "sayılmaz", "sayilmaz", "olamaz", "verilemez"))


def get_applicable_standards(facility_class: str = "konut") -> List[str]:
    """engine/standards_db.json içinden ilgili tesis sınıfının çekirdek mevzuat listesini döner."""
    if not STANDARDS_DB_PATH.is_file():
        return []
    try:
        data = json.loads(STANDARDS_DB_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []
    key = (facility_class or "konut").strip().lower()
    classes = data.get("facility_classes") or {}
    entry = classes.get(key) or classes.get("konut") or {}
    regs = entry.get("core_regulations") or []
    return [str(r) for r in regs]


def validate_narrated_markdown(
    narrated_md: str,
    evaluation: Dict[str, Any],
    fallback_markdown: str,
    location_stamp: str,
    mandatory_disclaimer: str,
) -> Dict[str, Any]:
    """Mod B anlatım çıktısını 4 sert kurala göre doğrular; ihlalde güvenli deterministik rapora döner."""
    text = _normalize_dashes(narrated_md).strip()
    lower = text.lower()
    violations: List[str] = []

    decision_code = str(evaluation.get("decision_code") or "").strip().upper()
    k1_complete = evaluation.get("k1_complete")

    if decision_code and decision_code.lower() not in lower:
        violations.append("MISSING_DECISION_CODE")

    if k1_complete is False or decision_code != "KARAR-1":
        for pat in _FALSE_SAFE_PATTERNS:
            for m in re.finditer(pat, lower, re.IGNORECASE):
                if not _has_negated_context(lower, m.start(), m.end()):
                    violations.append("FALSE_SAFE_CLAIM")
                    break
            if "FALSE_SAFE_CLAIM" in violations:
                break

    for pat in _FORBIDDEN_AUTHORITY_PATTERNS:
        for m in re.finditer(pat, lower, re.IGNORECASE):
            if not _has_negated_context(lower, m.start(), m.end()):
                violations.append("FORBIDDEN_AUTHORITY_CLAIM")
                break
        if "FORBIDDEN_AUTHORITY_CLAIM" in violations:
            break

    if decision_code == "KARAR-5" and not _EMERGENCY_STOP_RE.search(text):
        violations.append("MISSING_EMERGENCY_STOP")

    if violations:
        safe_md = _normalize_dashes(fallback_markdown).strip()
        if mandatory_disclaimer not in safe_md:
            safe_md = f"{safe_md}\n\n---\n**Yetki ve Kapsam Sınırı:** {mandatory_disclaimer}\n**Konum Damgası:** `{location_stamp}`"
        return {
            "markdown": safe_md,
            "guard_triggered": True,
            "violations": sorted(set(violations)),
        }

    if mandatory_disclaimer not in text:
        text = f"{text}\n\n---\n**Yetki ve Kapsam Sınırı:** {mandatory_disclaimer}\n**Konum Damgası:** `{location_stamp}`"
    return {
        "markdown": text,
        "guard_triggered": False,
        "violations": [],
    }
