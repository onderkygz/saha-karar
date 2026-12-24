"""7-point structured visual inspection contract, SHA-256 hashing, and blind-spot disclosure."""

from __future__ import annotations

import hashlib
import os
from typing import Any, Dict, List, Optional

ALLOWED_RCD_TYPES = {"type_a", "type_ac", "type_b", "missing", "unreadable"}
ALLOWED_BOOL_STATES = {"yes", "no", "unreadable"}

VISION_SCAN_CONTRACT: Dict[str, Any] = {
    "contract_version": "4.0.1",
    "evidence_tier": "K2",
    "instructions": (
        "Görsel model yalnızca fotoğrafta doğrudan görülebilen bulguları doldurmalıdır. "
        "Görülemeyen veya bulanık her alan 'unreadable' / null olarak bırakılmalıdır; "
        "sıva altı boru, topraklama Ohm değeri ve Meger izolasyonu fotoğraftan tahmin edilmez."
    ),
    "required_points_7": [
        "1. rcd_30ma_type: type_a | type_ac | type_b | missing | unreadable; inverter_or_pulsed_load_evidence (yes | no | unreadable)",
        "2. active_fuse_count (int >= 0) ve oversize_lighting_fuse (yes | no | unreadable)",
        "3. neutral_bar_blue_wire_count (int >= 0 veya null) ve earth_bar_populated (yes | no | unreadable)",
        "4. color_code_violation_ts_hd_308 (yes | no | unreadable)",
        "5. thermal_damage (yes | no | unreadable) ve loose_connection (yes | no | unreadable); thermal_damage_or_loose_cables (yes | no | unreadable) geriye dönük uyumluluk alanıdır",
        "6. bathroom_socket_within_60cm_zone (yes | no | unreadable) ve ip44_cover_missing (yes | no | unreadable)",
        "7. seller_claim_contradiction_notes (string veya null) ve photo_sha256 / photo_path",
    ],
    "mandatory_blind_spots_from_photo_only": [
        "Sıva altı borulama ve %40 doluluk oranı (fiziksel çekme testi gerektirir)",
        "Topraklama direnci (Ohm) ve TN sistemlerde hata çevrim empedansı Zs (K1 cihaz ölçümü gerekir)",
        "Meger 500V DC izolasyon direnci >= 1 MOhm (K1 cihaz ölçümü gerekir)",
        "30 mA RCD gerçek açma akımı ve süresi <300ms / <40ms (kalibrasyonlu RCD test cihazı gerekir)",
        "Kablo iç iletken gerçek bakır/CCA sahtelik teyidi (fiziksel kesit/ağırlık kontrolü gerekir)",
    ],
}


def compute_file_sha256(file_path: str) -> Optional[str]:
    """Compute SHA-256 hex digest for an existing local image file."""
    if not file_path or not os.path.isfile(file_path):
        return None
    h = hashlib.sha256()
    with open(file_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_vision_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and normalize the 7-point structured payload produced by a vision model."""
    errors: List[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Görsel yükü JSON nesnesi olmalıdır."], "normalized": None}

    rcd_type = str(payload.get("rcd_30ma_type", "unreadable")).strip().lower()
    if rcd_type not in ALLOWED_RCD_TYPES:
        errors.append(f"Geçersiz rcd_30ma_type: {rcd_type}. İzin verilenler: {sorted(ALLOWED_RCD_TYPES)}")

    active_fuses = payload.get("active_fuse_count")
    if active_fuses is not None:
        if not isinstance(active_fuses, int) or active_fuses < 0:
            errors.append("active_fuse_count negatif olmayan tam sayı olmalıdır.")

    neutral_wires = payload.get("neutral_bar_blue_wire_count")
    if neutral_wires is not None:
        if not isinstance(neutral_wires, int) or neutral_wires < 0:
            errors.append("neutral_bar_blue_wire_count negatif olmayan tam sayı olmalıdır.")

    bool_fields = [
        "oversize_lighting_fuse",
        "earth_bar_populated",
        "color_code_violation_ts_hd_308",
        "yellow_green_used_as_live_bridge",
        "bare_twisted_copper_busbar",
        "low_voltage_in_power_panel",
        "thermal_damage_or_loose_cables",
        "thermal_damage",
        "loose_connection",
        "bathroom_socket_within_60cm_zone",
        "ip44_cover_missing",
        "open_splices_in_ceiling",
        "zeroing_bridge_visible",
        "socket_wrong_phase_to_earth_terminal",
        "socket_missing_blue_neutral_wire",
        "socket_exposed_bare_copper",
        "socket_missing_plastic_box",
        "socket_near_gas_pipe",
        "missing_b10_lighting_breakers",
        "industrial_door_earth_strap_missing",
        "spd_fault_red_indicator",
        "capacitor_swollen_or_leaking",
        "ferrule_or_lug_missing",
        "inverter_or_pulsed_load_evidence",
        "rcd_300ma_visible",
        "panel_labels_missing",
        "loose_sockets_visible",
    ]
    normalized_bools: Dict[str, str] = {}
    for field in bool_fields:
        val = str(payload.get(field, "unreadable")).strip().lower()
        if val not in ALLOWED_BOOL_STATES:
            errors.append(f"Geçersiz {field}: {val}. İzin verilenler: yes, no, unreadable")
        else:
            normalized_bools[field] = val

    photo_path = payload.get("photo_path")
    photo_sha256 = payload.get("photo_sha256")
    if not photo_sha256 and isinstance(photo_path, str):
        photo_sha256 = compute_file_sha256(photo_path)

    column = payload.get("column_cable_visible")
    column_norm = None
    if column is not None:
        column_norm = str(column).strip().lower()
        if column_norm not in {"1.5", "2.5", "4", "4mm2", "6", "6mm2", "10", "10mm2", "unreadable"}:
            errors.append(f"Geçersiz column_cable_visible: {column}")

    if errors:
        return {"valid": False, "errors": errors, "normalized": None}

    normalized = {
        "evidence_tier": "K2",
        "rcd_30ma_type": rcd_type,
        "active_fuse_count": active_fuses,
        "neutral_bar_blue_wire_count": neutral_wires,
        **normalized_bools,
        "column_cable_visible": column_norm,
        "rcd_300ma_visible": normalized_bools.get("rcd_300ma_visible", "unreadable"),
        "panel_labels_missing": normalized_bools.get("panel_labels_missing", "unreadable"),
        "loose_sockets_visible": normalized_bools.get("loose_sockets_visible", "unreadable"),
        "seller_claim_contradiction_notes": payload.get("seller_claim_contradiction_notes"),
        "photo_path": photo_path,
        "photo_sha256": photo_sha256,
        "blind_spots": list(VISION_SCAN_CONTRACT["mandatory_blind_spots_from_photo_only"]),
    }
    return {"valid": True, "errors": [], "normalized": normalized}
