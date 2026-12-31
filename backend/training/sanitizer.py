"""Eğitim görseli anonimleştirme, EXIF/GPS silme, netlik kontrolü ve dHash tekilleştirme."""

from __future__ import annotations

import hashlib
import io
from typing import Any, Dict

from PIL import Image, ImageFilter, ImageOps, ImageStat

MIN_SHORT_SIDE = 720
MAX_LONG_SIDE = 1600
BLUR_STD_THRESHOLD = 10.0


def compute_dhash(img: Image.Image, hash_size: int = 8) -> str:
    """Algısal fark özeti (64-bit dHash, 16 hex karakter)."""
    gray = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = list(gray.tobytes())
    bits = 0
    for row in range(hash_size):
        row_start = row * (hash_size + 1)
        for col in range(hash_size):
            bits = (bits << 1) | (1 if pixels[row_start + col] > pixels[row_start + col + 1] else 0)
    return f"{bits:016x}"


def hamming_distance(hash_a: str, hash_b: str) -> int:
    """İki 64-bit hex dHash arasındaki Hamming bit farkını döner."""
    return (int(hash_a, 16) ^ int(hash_b, 16)).bit_count()


def sanitize_image_for_training(raw_bytes: bytes, quality: int = 88) -> Dict[str, Any]:
    """Ham görseli eğitim havuzu için doğrular ve EXIF/GPS meta verisinden arındırır."""
    if not raw_bytes:
        return {"accepted": False, "reason": "EMPTY_FILE"}

    try:
        with Image.open(io.BytesIO(raw_bytes)) as src:
            img = ImageOps.exif_transpose(src).convert("RGB")
    except Exception:
        return {"accepted": False, "reason": "INVALID_IMAGE"}

    width, height = img.size
    if min(width, height) < MIN_SHORT_SIDE:
        return {
            "accepted": False,
            "reason": "LOW_RESOLUTION",
            "width": width,
            "height": height,
        }

    # Bulanıklık kontrolü (1024px normalize kopyada kenar detayı standart sapması)
    blur_probe = img.convert("L")
    blur_probe.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    pw, ph = blur_probe.size
    edge_img = blur_probe.filter(ImageFilter.FIND_EDGES)
    pad = min(10, pw // 10, ph // 10)
    if pad > 0:
        edge_img = edge_img.crop((pad, pad, pw - pad, ph - pad))
    edge_std = float(ImageStat.Stat(edge_img).stddev[0])
    if edge_std < BLUR_STD_THRESHOLD:
        return {
            "accepted": False,
            "reason": "BLURRY",
            "width": width,
            "height": height,
            "edge_std": round(edge_std, 2),
        }

    # EXIF/GPS/XMP meta verisinden tamamen kopuk temiz RGB kopya
    clean = Image.new("RGB", img.size)
    clean.paste(img)
    if max(clean.size) > MAX_LONG_SIDE:
        clean.thumbnail((MAX_LONG_SIDE, MAX_LONG_SIDE), Image.Resampling.LANCZOS)

    dhash = compute_dhash(clean)
    buf = io.BytesIO()
    clean.save(buf, format="JPEG", quality=quality, optimize=True)
    clean_bytes = buf.getvalue()
    clean_sha256 = hashlib.sha256(clean_bytes).hexdigest()

    return {
        "accepted": True,
        "reason": "OK",
        "clean_bytes": clean_bytes,
        "clean_sha256": clean_sha256,
        "phash": dhash,
        "width": clean.size[0],
        "height": clean.size[1],
        "size_bytes": len(clean_bytes),
        "edge_std": round(edge_std, 2),
    }
