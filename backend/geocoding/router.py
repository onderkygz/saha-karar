"""Geocoding API uçları (F1 adım 10 + Faz 0 fallback). Nominatim + Photon TR fallback."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/geocode", tags=["geocoding"])

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
PHOTON_URL = "https://photon.komoot.io/api/"
DEFAULT_USER_AGENT = "SahaKarar-Beta/4.1 (+https://app.92-6-72-58.sslip.io)"


def _get_user_agent() -> str:
    return (os.getenv("GEOCODING_USER_AGENT") or DEFAULT_USER_AGENT).strip()


def _in_turkey_bbox(lat: float, lon: float) -> bool:
    return 35.8 <= lat <= 42.2 and 25.6 <= lon <= 45.0


def _pick_photon_tr_feature(features: list[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    for feat in features:
        props = feat.get("properties") or {}
        coords = (feat.get("geometry") or {}).get("coordinates") or []
        if len(coords) < 2:
            continue
        lon, lat = float(coords[0]), float(coords[1])
        country = str(props.get("countrycode") or "").upper()
        if country == "TR" or _in_turkey_bbox(lat, lon):
            parts = [
                props.get("name"),
                props.get("street"),
                props.get("district"),
                props.get("city") or props.get("county"),
                props.get("state"),
                props.get("country"),
            ]
            display_name = ", ".join(str(p) for p in parts if p)
            return {
                "lat": lat,
                "lon": lon,
                "display_name": display_name,
            }
    return None


class GeocodeRequest(BaseModel):
    address: str


@router.get("/lookup")
async def geocode_address(
    address: str = Query(..., min_length=3, description="Çözümlenecek adres"),
) -> Dict[str, Any]:
    """Adres -> koordinat çözümlemesi (önce Nominatim, hata/boşta Photon TR fallback)."""

    headers = {"User-Agent": _get_user_agent()}
    nominatim_params = {
        "q": address,
        "format": "json",
        "limit": 1,
        "countrycodes": "tr",
    }

    last_error: Optional[str] = None
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(NOMINATIM_URL, params=nominatim_params, headers=headers)
            resp.raise_for_status()
            results = resp.json()
        if results:
            result = results[0]
            return {
                "address": address,
                "lat": float(result["lat"]),
                "lon": float(result["lon"]),
                "display_name": result.get("display_name", ""),
                "source": "nominatim",
            }
    except httpx.HTTPError as exc:
        last_error = f"nominatim: {exc}"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                PHOTON_URL,
                params={"q": address, "limit": 5},
                headers=headers,
            )
            resp.raise_for_status()
            payload = resp.json()
        picked = _pick_photon_tr_feature(payload.get("features") or [])
        if picked is not None:
            return {
                "address": address,
                "lat": picked["lat"],
                "lon": picked["lon"],
                "display_name": picked["display_name"],
                "source": "photon_fallback",
            }
    except httpx.HTTPError as exc:
        detail = f"Geocoding servisine erişilemedi ({last_error or 'nominatim boş'}; photon: {exc})"
        raise HTTPException(status_code=502, detail=detail)

    if last_error:
        raise HTTPException(status_code=502, detail=f"Geocoding servisine erişilemedi ({last_error}; photon TR eşleşmesi yok).")
    raise HTTPException(status_code=404, detail="Adres bulunamadı.")
