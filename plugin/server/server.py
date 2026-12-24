#!/usr/bin/env python3
"""Standalone Zero-Dependency MCP Server (JSON-RPC 2.0 over stdio) for Elektrik Ekspertiz Plugin."""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from typing import Any, Dict, List, Optional

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from decision_engine import evaluate_session, validate_measurements
from directive_builder import PHOTO_TYPES, build_vision_directive
from geofence import DEFAULT_RADIUS_M, get_geofence_mode, validate_ticket, verify_location_gate
from report_builder import build_markdown_report
from vision_schema import VISION_SCAN_CONTRACT, validate_vision_payload

SERVER_NAME = "elektrik-ekspertiz"
SERVER_VERSION = "4.0.1"
PROTOCOL_VERSION = "2024-11-05"
STANDARDS_DB_PATH = os.path.join(SCRIPT_DIR, "standards_db.json")


class InspectionEngine:
    """Stateful in-memory session orchestrator enforcing geofence and vision gates."""

    def __init__(self, default_mode: Optional[str] = None) -> None:
        self.default_mode = get_geofence_mode(default_mode)
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def start_inspection_session(self, args: Dict[str, Any]) -> Dict[str, Any]:
        session_id = f"exp_{uuid.uuid4().hex[:12]}"
        mode = get_geofence_mode(args.get("geofence_mode") or self.default_mode)
        session = {
            "session_id": session_id,
            "created_at": int(time.time()),
            "state": "INIT",
            "geofence_mode": mode,
            "location_stamp": "LOCATION_NOT_CHECKED",
            "ticket_info": None,
            "context": {
                "declared_address": args.get("declared_address", ""),
                "declared_lat": args.get("declared_lat"),
                "declared_lon": args.get("declared_lon"),
                "facility_class": args.get("facility_class", "konut"),
                "earthing_system": args.get("earthing_system", "TT"),
                "installation_status": args.get("installation_status", "yeni_tesis"),
                "supply_phase": args.get("supply_phase", "1F_230V"),
                "single_meter_building": bool(args.get("single_meter_building", False)),
                "high_power_appliance_kw": args.get("high_power_appliance_kw"),
                "brand_claimed_as_certificate": bool(args.get("brand_claimed_as_certificate", False)),
            },
            "emergency_flags": args.get("emergency_flags") or {},
            "out_of_scope_domain": args.get("out_of_scope_domain"),
            "vision": None,
            "measurements": None,
        }
        self.sessions[session_id] = session
        return {
            "ok": True,
            "session_id": session_id,
            "state": session["state"],
            "geofence_mode": mode,
            "next_step": "verify_location_gate",
        }

    def verify_location_gate(self, args: Dict[str, Any]) -> Dict[str, Any]:
        session_id = args.get("session_id", "")
        session = self.sessions.get(session_id)
        if not session:
            return {"ok": False, "error_code": "SESSION_NOT_FOUND", "reason": "Geçersiz session_id."}

        ctx = session["context"]
        declared_lat = args.get("declared_lat", ctx.get("declared_lat"))
        declared_lon = args.get("declared_lon", ctx.get("declared_lon"))
        device_lat = args.get("device_lat")
        device_lon = args.get("device_lon")
        radius_m = float(args.get("radius_m", DEFAULT_RADIUS_M))
        mode = get_geofence_mode(args.get("geofence_mode") or session["geofence_mode"])

        gate = verify_location_gate(
            session_id=session_id,
            declared_lat=declared_lat,
            declared_lon=declared_lon,
            device_lat=device_lat,
            device_lon=device_lon,
            radius_m=radius_m,
            mode=mode,
            now_ts=args.get("now_ts"),
        )
        session["location_stamp"] = gate["location_stamp"]
        if not gate["allowed"]:
            session["state"] = "BLOCKED_LOCATION"
            session["ticket_info"] = None
            return {"ok": False, **gate}

        session["state"] = "GATE_PASSED"
        session["ticket_info"] = {
            "ticket": gate["ticket"],
            "expires_at": gate["expires_at"],
            "mode": gate["mode"],
            "signing_secret": gate["signing_secret"],
        }
        # Never expose signing_secret to caller
        safe_gate = {k: v for k, v in gate.items() if k != "signing_secret"}
        return {"ok": True, "session_id": session_id, "state": session["state"], **safe_gate}

    def _require_valid_gate(self, session: Dict[str, Any], ticket: Optional[str], now_ts: Optional[int] = None) -> Optional[Dict[str, Any]]:
        if session["state"] == "BLOCKED_LOCATION":
            return {
                "ok": False,
                "error_code": "LOCATION_MISMATCH",
                "reason": "Oturum konum uyuşmazlığı nedeniyle kilitli; görsel tarama yapılamaz.",
            }
        tinfo = session.get("ticket_info")
        if not tinfo:
            if session["geofence_mode"] == "test_bypass":
                # Auto-stamp test bypass if caller skipped verify_location_gate in test mode
                session["location_stamp"] = "TEST_MODE_LOCATION_UNVERIFIED"
                return None
            return {
                "ok": False,
                "error_code": "LOCATION_GATE_REQUIRED",
                "reason": "Strict modda görsel tarama öncesi verify_location_gate zorunludur.",
            }
        provided = ticket or tinfo.get("ticket")
        check = validate_ticket(
            session_id=session["session_id"],
            ticket=provided,
            expires_at=tinfo.get("expires_at"),
            mode=tinfo.get("mode", session["geofence_mode"]),
            signing_secret=tinfo.get("signing_secret"),
            now_ts=now_ts,
        )
        if not check["valid"]:
            return {"ok": False, "error_code": check["error_code"], "reason": check["reason"]}
        return None

    def get_vision_scan_contract(self, args: Dict[str, Any]) -> Dict[str, Any]:
        session_id = args.get("session_id", "")
        session = self.sessions.get(session_id)
        if not session:
            return {"ok": False, "error_code": "SESSION_NOT_FOUND", "reason": "Geçersiz session_id."}

        err = self._require_valid_gate(session, args.get("ticket"), now_ts=args.get("now_ts"))
        if err:
            return err

        ctx = session["context"]
        photo_type = str(args.get("photo_type", "pano")).strip().lower()
        directive = build_vision_directive(
            facility_class=ctx.get("facility_class", "konut"),
            photo_type=photo_type,
            earthing_system=ctx.get("earthing_system", "TT"),
        )
        return {
            "ok": True,
            "session_id": session_id,
            "location_stamp": session["location_stamp"],
            "ai_directive": directive,
            "vision_contract": VISION_SCAN_CONTRACT,
        }

    def submit_visual_and_measurement_evidence(self, args: Dict[str, Any]) -> Dict[str, Any]:
        session_id = args.get("session_id", "")
        session = self.sessions.get(session_id)
        if not session:
            return {"ok": False, "error_code": "SESSION_NOT_FOUND", "reason": "Geçersiz session_id."}

        vision_payload = args.get("vision_findings")
        if vision_payload is not None:
            err = self._require_valid_gate(session, args.get("ticket"), now_ts=args.get("now_ts"))
            if err:
                return err
            checked = validate_vision_payload(vision_payload)
            if not checked["valid"]:
                return {"ok": False, "error_code": "INVALID_VISION_SCHEMA", "errors": checked["errors"]}
            session["vision"] = checked["normalized"]

        if args.get("measurements") is not None:
            errors = validate_measurements(
                args["measurements"],
                session.get("context", {}).get("earthing_system", "TT"),
            )
            if errors:
                return {"ok": False, "error_code": "INVALID_MEASUREMENT", "errors": errors}
            session["measurements"] = args["measurements"]
        if args.get("emergency_flags") is not None:
            session["emergency_flags"] = args["emergency_flags"]
        if args.get("out_of_scope_domain") is not None:
            session["out_of_scope_domain"] = args["out_of_scope_domain"]

        session["state"] = "EVIDENCE_LOGGED"
        return {
            "ok": True,
            "session_id": session_id,
            "state": session["state"],
            "location_stamp": session["location_stamp"],
            "has_k2_vision": session["vision"] is not None,
            "has_k1_measurements": session["measurements"] is not None,
        }

    def get_standards_reference(self, args: Dict[str, Any]) -> Dict[str, Any]:
        topic = str(args.get("topic", "all")).strip().lower()
        with open(STANDARDS_DB_PATH, "r", encoding="utf-8") as fh:
            db = json.load(fh)
        if topic in db:
            return {"ok": True, "topic": topic, "data": db[topic]}
        return {"ok": True, "topic": "all", "data": db}

    def evaluate_and_generate_report(self, args: Dict[str, Any]) -> Dict[str, Any]:
        session_id = args.get("session_id", "")
        session = self.sessions.get(session_id)
        if not session:
            return {"ok": False, "error_code": "SESSION_NOT_FOUND", "reason": "Geçersiz session_id."}

        evaluation = evaluate_session(session)
        report_level = str(args.get("report_level", "L2")).upper()
        markdown = build_markdown_report(session, evaluation, report_level=report_level)
        session["state"] = "EVALUATED"
        return {
            "ok": True,
            "session_id": session_id,
            "report_level": report_level,
            "evaluation": evaluation,
            "markdown_report": markdown,
        }


TOOLS_SCHEMA: List[Dict[str, Any]] = [
    {
        "name": "start_inspection_session",
        "description": "Yeni bir konut elektrik tesisatı ekspertiz oturumu başlatır ve şebeke/tesis bağlamını (TT/TN/IT, Yeni/Mevcut, 1F/3F) kilitler.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "declared_address": {"type": "string"},
                "declared_lat": {"type": "number"},
                "declared_lon": {"type": "number"},
                "facility_class": {"type": "string", "enum": ["konut", "ticari", "endustriyel"], "default": "konut"},
                "earthing_system": {"type": "string", "enum": ["TT", "TN-S", "TN-C-S", "IT", "unknown"]},
                "installation_status": {"type": "string", "enum": ["yeni_tesis", "buyuk_tadilat", "mevcut_degismeyen", "onarim", "gecici_santiye"]},
                "supply_phase": {"type": "string", "enum": ["1F_230V", "3F_400V"]},
                "single_meter_building": {"type": "boolean"},
                "high_power_appliance_kw": {"type": "number"},
                "geofence_mode": {"type": "string", "enum": ["test_bypass", "strict"]},
            },
            "required": ["declared_address"],
        },
    },
    {
        "name": "verify_location_gate",
        "description": "Beyan edilen adres koordinatı ile cihaz GPS konumunu Haversine ile kıyaslar. strict modda eşleşmezse görsel taramayı kilitler; geçerse 30 dk imzalı bilet üretir. test_bypass modda test damgasıyla geçiş verir.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "declared_lat": {"type": "number"},
                "declared_lon": {"type": "number"},
                "device_lat": {"type": "number"},
                "device_lon": {"type": "number"},
                "radius_m": {"type": "number", "default": 100},
                "geofence_mode": {"type": "string", "enum": ["test_bypass", "strict"]},
            },
            "required": ["session_id"],
        },
    },
    {
        "name": "get_vision_scan_contract",
        "description": "Konum kilidini doğrular ve tesis sınıfı (konut/ticari/endustriyel) ile fotoğraf türüne (pano/priz/sayac_kofre/banyo_islak_hacim/asma_tavan_buat/endustriyel_pano_kompanzasyon) özel sıfır gürültülü adım adım görsel inceleme talimatı ve JSON şablonu üretir.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "ticket": {"type": "string"},
                "photo_type": {
                    "type": "string",
                    "enum": list(PHOTO_TYPES.keys()),
                    "default": "pano",
                },
            },
            "required": ["session_id"],
        },
    },
    {
        "name": "submit_visual_and_measurement_evidence",
        "description": "Görsel modelin çıkardığı K2 pano/banyo bulgularını (SHA-256 hash ile) ve varsa K1 cihaz ölçümlerini (Ohm, Meger, Zs, RCD testi) oturuma kaydeder.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "ticket": {"type": "string"},
                "vision_findings": {"type": "object"},
                "measurements": {"type": "object"},
                "emergency_flags": {"type": "object"},
                "out_of_scope_domain": {"type": "string"},
            },
            "required": ["session_id"],
        },
    },
    {
        "name": "evaluate_and_generate_report",
        "description": "Deterministik Bilirkişi v3.2 karar motorunu çalıştırır (0-100 skor, KARAR-1..6, 7 negatif kural) ve L2 özet veya L3 7 bölümlü Bilirkişi Ön Raporu üretir.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "report_level": {"type": "string", "enum": ["L2", "L3"], "default": "L2"},
            },
            "required": ["session_id"],
        },
    },
    {
        "name": "get_standards_reference",
        "description": "Sigorta kutusu ve priz için Türkiye ve dünya standartlarını (TS HD 308 S2, IEC 60884-1, TS 40, BS 1363, NEC, GB/T 6995, kablo kesit-sigorta tablosu ve bağlantı kuralları) JSON olarak döndürür.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "enum": ["all", "wire_color_standards", "cable_gauge_and_breaker_table_copper", "distribution_board_standards", "socket_outlet_standards"],
                    "default": "all",
                }
            },
        },
    },
]


def handle_jsonrpc_message(engine: InspectionEngine, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Process one JSON-RPC 2.0 request and return a response dict (or None for notifications)."""
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SCHEMA}}

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        dispatch = {
            "start_inspection_session": engine.start_inspection_session,
            "verify_location_gate": engine.verify_location_gate,
            "get_vision_scan_contract": engine.get_vision_scan_contract,
            "submit_visual_and_measurement_evidence": engine.submit_visual_and_measurement_evidence,
            "evaluate_and_generate_report": engine.evaluate_and_generate_report,
            "get_standards_reference": engine.get_standards_reference,
        }
        fn = dispatch.get(tool_name)
        if not fn:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
            }
        result = fn(arguments)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                "isError": not bool(result.get("ok", True)),
            },
        }

    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    """Run JSON-RPC 2.0 MCP server over stdin/stdout (newline-delimited JSON)."""
    engine = InspectionEngine()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue

        resp = handle_jsonrpc_message(engine, msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    serve_stdio()
