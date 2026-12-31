#!/usr/bin/env python3
"""Master Operator bilgi tabanını doğrular (61 benzersiz URL, 9x4=36 dosya, sıfır aktif Figma)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SKILLS_ROOT = Path(__file__).resolve().parent
CATALOG_PATH = SKILLS_ROOT / "TOOL_CATALOG_MATRIX.json"
REQUIRED_PACK_FILES = (
    "01_ui_and_visual_map.json",
    "02_api_cli_mcp_bridges.json",
    "03_master_workflows.md",
    "04_edge_cases_and_fixes.json",
)
EXPECTED_UNIQUE_URLS = 61


def main() -> int:
    errors: list[str] = []
    if not CATALOG_PATH.is_file():
        print("HATA: TOOL_CATALOG_MATRIX.json bulunamadı.")
        return 1

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    tools = catalog.get("tools", [])
    packs = catalog.get("mastery_packs", [])

    urls = [t.get("url") for t in tools]
    if len(urls) != EXPECTED_UNIQUE_URLS:
        errors.append(f"Benzersiz URL sayısı {EXPECTED_UNIQUE_URLS} bekleniyordu, bulunan: {len(urls)}")
    if len(set(urls)) != len(urls):
        errors.append("TOOL_CATALOG_MATRIX.json içinde tekrarlanan URL var.")

    # Aktif araçlarda Figma kesinlikle bulunmamalı
    for t in tools:
        blob = f"{t.get('slug', '')} {t.get('url', '')} {t.get('local_bridge') or ''}".lower()
        if "figma" in blob:
            errors.append(f"Aktif araç listesinde yasaklı Figma referansı: {t.get('slug')}")
        if t.get("mastery_pack") not in packs:
            errors.append(f"Tanımsız mastery_pack ({t.get('slug')}): {t.get('mastery_pack')}")

    # 9 paketin her birinde 4 dosya ve geçerli JSON kontrolü
    total_pack_files = 0
    for pack in packs:
        pack_dir = SKILLS_ROOT / pack
        if not pack_dir.is_dir():
            errors.append(f"Eksik paket klasörü: {pack_dir}")
            continue
        for fname in REQUIRED_PACK_FILES:
            fpath = pack_dir / fname
            if not fpath.is_file():
                errors.append(f"Eksik dosya: {pack}/{fname}")
                continue
            total_pack_files += 1
            text = fpath.read_text(encoding="utf-8").strip()
            if not text:
                errors.append(f"Boş dosya: {pack}/{fname}")
                continue
            if fname.endswith(".json"):
                try:
                    data = json.loads(text)
                except json.JSONDecodeError as exc:
                    errors.append(f"Geçersiz JSON ({pack}/{fname}): {exc}")
                    continue
                # Aktif MCP/köprü listelerinde figma yasağı
                if fname == "02_api_cli_mcp_bridges.json":
                    active_text = json.dumps(data.get("mcp_tools", []) + data.get("local_skills", [])).lower()
                    if "figma" in active_text:
                        errors.append(f"Aktif köprülerde Figma bulundu: {pack}/{fname}")
                # pending_live_dom_capture dosyalarında uydurma DOM seçicisi olmamalı
                if fname == "01_ui_and_visual_map.json" and data.get("evidence_status") == "pending_live_dom_capture":
                    selectors = data.get("dom_selectors")
                    if selectors not in ([], {}, None):
                        errors.append(f"Canlı taranmamış pakette uydurma dom_selectors tespit edildi: {pack}/{fname}")

    if errors:
        for err in errors:
            print(f"HATA: {err}")
        return 1

    print(
        f"OK: {len(urls)} benzersiz URL, {len(packs)} paket, {total_pack_files} öğrenim dosyası doğrulandı "
        f"(aktif Figma referansı: 0)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
