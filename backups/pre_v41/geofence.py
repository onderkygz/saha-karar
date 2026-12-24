"""Geofence gate, Haversine distance calculator, and 30-minute HMAC check-in ticket."""

from __future__ import annotations

import hashlib
import hmac
import math
import os
import secrets
import time
from typing import Any, Dict, Optional

DEFAULT_RADIUS_M = 100.0
DEFAULT_TICKET_TTL_SECONDS = 1800  # 30 minutes for basement meter rooms without GPS


def get_geofence_mode(override_mode: Optional[str] = None) -> str:
    mode = (override_mode or os.environ.get("GEOFENCE_MODE", "test_bypass")).strip().lower()
    return "strict" if mode == "strict" else "test_bypass"


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in meters between two WGS84 coordinates."""
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(r * c, 2)


def _sign_ticket(secret_key: str, session_id: str, expires_at: int, mode: str) -> str:
    payload = f"{session_id}|{expires_at}|{mode}".encode("utf-8")
    return hmac.new(secret_key.encode("utf-8"), payload, hashlib.sha256).hexdigest()


def verify_location_gate(
    session_id: str,
    declared_lat: Optional[float],
    declared_lon: Optional[float],
    device_lat: Optional[float],
    device_lon: Optional[float],
    radius_m: float = DEFAULT_RADIUS_M,
    mode: Optional[str] = None,
    secret_key: Optional[str] = None,
    ttl_seconds: int = DEFAULT_TICKET_TTL_SECONDS,
    now_ts: Optional[int] = None,
) -> Dict[str, Any]:
    """Evaluate address-to-device location match and issue an HMAC check-in ticket."""
    active_mode = get_geofence_mode(mode)
    signing_secret = secret_key or os.environ.get("GEOFENCE_SECRET") or secrets.token_hex(16)
    now = int(now_ts if now_ts is not None else time.time())
    expires_at = now + int(ttl_seconds)

    distance_m: Optional[float] = None
    if (
        declared_lat is not None
        and declared_lon is not None
        and device_lat is not None
        and device_lon is not None
    ):
        distance_m = haversine_meters(declared_lat, declared_lon, device_lat, device_lon)

    if active_mode == "test_bypass":
        ticket = _sign_ticket(signing_secret, session_id, expires_at, active_mode)
        return {
            "allowed": True,
            "status": "TEST_BYPASS_ALLOWED",
            "location_stamp": "TEST_MODE_LOCATION_UNVERIFIED",
            "mode": active_mode,
            "distance_m": distance_m,
            "radius_m": radius_m,
            "ticket": ticket,
            "expires_at": expires_at,
            "signing_secret": signing_secret,
            "reason": (
                "Test modu (GEOFENCE_MODE=test_bypass) aktif: konum kilidi geçici olarak "
                "esnetildi. Çıktı saha konum onaylı sayılmaz."
            ),
        }

    # Strict production enforcement
    if distance_m is None:
        return {
            "allowed": False,
            "status": "BLOCKED_LOCATION",
            "error_code": "MISSING_COORDINATES",
            "location_stamp": "LOCATION_VERIFICATION_FAILED",
            "mode": active_mode,
            "distance_m": None,
            "radius_m": radius_m,
            "ticket": None,
            "expires_at": None,
            "reason": (
                "Strict modda beyan edilen adres ve cihaz GPS koordinatları olmadan "
                "görsel tarama başlatılamaz."
            ),
        }

    if distance_m > radius_m:
        return {
            "allowed": False,
            "status": "BLOCKED_LOCATION",
            "error_code": "LOCATION_MISMATCH",
            "location_stamp": "LOCATION_MISMATCH_BLOCKED",
            "mode": active_mode,
            "distance_m": distance_m,
            "radius_m": radius_m,
            "ticket": None,
            "expires_at": None,
            "reason": (
                f"Konum eşleşmedi: cihaz beyan edilen adresten {distance_m} m uzakta "
                f"(izin verilen yarıçap: {radius_m} m). Görsel tarama kilitlendi."
            ),
        }

    ticket = _sign_ticket(signing_secret, session_id, expires_at, active_mode)
    return {
        "allowed": True,
        "status": "VERIFIED",
        "location_stamp": "FIELD_LOCATION_VERIFIED",
        "mode": active_mode,
        "distance_m": distance_m,
        "radius_m": radius_m,
        "ticket": ticket,
        "expires_at": expires_at,
        "signing_secret": signing_secret,
        "reason": (
            f"Konum doğrulandı ({distance_m} m <= {radius_m} m). Bodrum/kat holü "
            "çekimleri için 30 dakikalık imzalı check-in bileti oluşturuldu."
        ),
    }


def validate_ticket(
    session_id: str,
    ticket: Optional[str],
    expires_at: Optional[int],
    mode: str,
    signing_secret: Optional[str],
    now_ts: Optional[int] = None,
) -> Dict[str, Any]:
    """Verify check-in ticket authenticity and TTL before allowing vision scan."""
    now = int(now_ts if now_ts is not None else time.time())
    if not ticket or not expires_at or not signing_secret:
        return {
            "valid": False,
            "error_code": "MISSING_TICKET",
            "reason": "Önce verify_location_gate ile konum kapısından geçilmelidir.",
        }
    if now > int(expires_at):
        return {
            "valid": False,
            "error_code": "TICKET_EXPIRED",
            "reason": "30 dakikalık konum check-in bileti süresi doldu; yeniden doğrulama gerekir.",
        }
    expected = _sign_ticket(signing_secret, session_id, int(expires_at), mode)
    if not hmac.compare_digest(ticket, expected):
        return {
            "valid": False,
            "error_code": "INVALID_TICKET",
            "reason": "Konum bileti imzası geçersiz.",
        }
    return {"valid": True, "error_code": None, "reason": "Bilet geçerli."}
