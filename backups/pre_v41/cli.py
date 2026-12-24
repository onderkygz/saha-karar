#!/usr/bin/env python3
"""Standalone CLI runner for Elektrik Ekspertiz Plugin (runs without any MCP host)."""

from __future__ import annotations

import argparse
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from server import InspectionEngine


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Konut Elektrik Tesisatı Bağımsız Ekspertiz CLI (v3.1)"
    )
    parser.add_argument("--input", required=True, help="Girdi JSON dosya yolu")
    parser.add_argument("--level", choices=["L2", "L3"], default="L2", help="Rapor seviyesi")
    parser.add_argument(
        "--mode",
        choices=["test_bypass", "strict"],
        default=None,
        help="Konum kilidi modu (varsayılan: GEOFENCE_MODE env veya test_bypass)",
    )
    parser.add_argument("--json-only", action="store_true", help="Yalnız JSON çıktı ver")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    engine = InspectionEngine(default_mode=args.mode)
    s = engine.start_inspection_session(payload.get("session", {}))
    sid = s["session_id"]

    gate_args = {"session_id": sid, **(payload.get("location") or {})}
    if args.mode:
        gate_args["geofence_mode"] = args.mode
    gate = engine.verify_location_gate(gate_args)

    if not gate["ok"]:
        print(json.dumps(gate, ensure_ascii=False, indent=2))
        return 2

    sub = engine.submit_visual_and_measurement_evidence(
        {
            "session_id": sid,
            "ticket": gate.get("ticket"),
            "vision_findings": payload.get("vision_findings"),
            "measurements": payload.get("measurements"),
            "emergency_flags": payload.get("emergency_flags"),
            "out_of_scope_domain": payload.get("out_of_scope_domain"),
        }
    )
    if not sub["ok"]:
        print(json.dumps(sub, ensure_ascii=False, indent=2))
        return 3

    out = engine.evaluate_and_generate_report({"session_id": sid, "report_level": args.level})
    if args.json_only:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(out["markdown_report"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
