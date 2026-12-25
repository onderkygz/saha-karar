"""Geocoding API uçları (F1 adım 10). Nominatim kullanım politikasına uygun."""

from __future__ import annotations

from typing import Any, Dict

import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/geocode", tags=["geocoding"])

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "SahaKarar/1.0 (saha-karar@example.com)"


class GeocodeRequest(BaseModel):
    address: str


@router.get("/lookup")
async def geocode_address(
    address: str = Query(..., min_length=3, description="Çözümlenecek adres"),
) -> Dict[str, Any]:
    """Adres -> koordinat çözümlemesi (Nominatim)."""

    headers = {"User-Agent": USER_AGENT}
    params = {
        "q": address,
        "format": "json",
        "limit": 1,
        "countrycodes": "tr",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(NOMINATIM_URL, params=params, headers=headers)
            resp.raise_for_status()
            results = resp.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Geocoding servisine erişilemedi: {exc}")

    if not results:
        raise HTTPException(status_code=404, detail="Adres bulunamadı.")

    result = results[0]
    return {
        "address": address,
        "lat": float(result["lat"]),
        "lon": float(result["lon"]),
        "display_name": result.get("display_name", ""),
        "source": "nominatim",
    }
