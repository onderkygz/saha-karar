"""NVIDIA NIM / Vision + OCR-v2 client wired to the 360-degree Turkish electrical standards directive."""

from __future__ import annotations

import base64
import io
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
from PIL import Image, ImageOps

ROOT_CHARACTER_PATH = Path(__file__).resolve().parent / "prompts" / "root_character.md"


def load_root_character() -> str:
    if ROOT_CHARACTER_PATH.is_file():
        return ROOT_CHARACTER_PATH.read_text(encoding="utf-8").strip()
    return (
        "Sen Türkiye elektrik tesisatı standartlarına göre çalışan tarafsız, kanıta dayalı "
        "K2 görsel inceleme çıkarıcısısın. Görülemeyen her alanı 'unreadable' veya null bırak."
    )


def get_nvidia_config() -> Dict[str, Any]:
    primary_key = (os.getenv("NVIDIA_PRIMARY_API_KEY") or os.getenv("NVIDIA_API_KEY") or "").strip()
    secondary_key = (os.getenv("NVIDIA_SECONDARY_API_KEY") or primary_key).strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    base_url = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").rstrip("/")
    ocr_enabled = os.getenv("NVIDIA_OCR_ENABLED", "false").strip().lower() in {"1", "true", "yes"}
    ocr_url = os.getenv("NVIDIA_OCR_URL", "https://ai.api.nvidia.com/v1/cv/nvidia/nemotron-ocr-v2").strip()
    model = os.getenv("NVIDIA_VISION_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b").strip()
    fallback_model = os.getenv("NVIDIA_FALLBACK_MODEL", "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning").strip()
    gemini_model = os.getenv("GEMINI_VISION_MODEL", "gemini-flash-latest").strip()
    return {
        "configured": bool(primary_key or secondary_key or gemini_key),
        "primary_configured": bool(primary_key),
        "secondary_configured": bool(secondary_key),
        "gemini_configured": bool(gemini_key),
        "ocr_enabled": ocr_enabled,
        "base_url": base_url,
        "ocr_url": ocr_url,
        "model": model,
        "fallback_model": fallback_model,
        "gemini_model": gemini_model,
        "primary_key": primary_key,
        "secondary_key": secondary_key,
        "gemini_key": gemini_key,
    }


def _extract_json_block(text: str) -> Dict[str, Any]:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", raw)
        if not match:
            raise ValueError("NVIDIA Vision yanıtında geçerli JSON nesnesi bulunamadı.")
        return json.loads(match.group(0))


def prepare_ocr_data_url(image_data_url: str, max_b64_bytes: int = 165_000) -> str:
    """EXIF soyulmuş ve base64 boyutu max_b64_bytes altında olan JPEG OCR kopyası üretir."""
    if "," not in image_data_url:
        return image_data_url
    _, b64_part = image_data_url.split(",", 1)
    if len(b64_part) <= max_b64_bytes:
        return image_data_url
    raw_bytes = base64.b64decode(b64_part)
    with Image.open(io.BytesIO(raw_bytes)) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        clean = Image.new("RGB", img.size)
        clean.paste(img)
        if max(clean.size) > 1280:
            clean.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
        for max_side in (1280, 1024, 800):
            work = clean.copy()
            if max(work.size) > max_side:
                work.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            for quality in (88, 80, 70):
                buf = io.BytesIO()
                work.save(buf, format="JPEG", quality=quality, optimize=True)
                encoded = base64.b64encode(buf.getvalue()).decode("ascii")
                if len(encoded) <= max_b64_bytes:
                    return f"data:image/jpeg;base64,{encoded}"
    return image_data_url


async def run_nemotron_ocr(image_data_url: str, timeout_seconds: float = 30.0) -> List[str]:
    """Optional micro-label OCR pre-pass (enabled only when NVIDIA_OCR_ENABLED=true)."""
    cfg = get_nvidia_config()
    if not cfg["ocr_enabled"] or not cfg["secondary_key"] or "," not in image_data_url:
        return []
    prepared_url = prepare_ocr_data_url(image_data_url)
    b64_part = prepared_url.split(",", 1)[1]
    if len(b64_part) >= 175_000:
        return []

    headers = {
        "Authorization": f"Bearer {cfg['secondary_key']}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    payload = {"input": [{"type": "image_url", "url": prepared_url}]}

    try:
        async with httpx.AsyncClient(timeout=timeout_seconds) as client:
            resp = await client.post(cfg["ocr_url"], headers=headers, json=payload)
            if resp.status_code >= 400:
                return []
            data = resp.json()
        texts: List[str] = []
        for item in data.get("data", []):
            for det in item.get("text_detections", []):
                pred = (det.get("text_prediction") or {}).get("text", "").strip()
                if pred:
                    texts.append(pred)
        return texts[:40]
    except Exception:
        return []


async def _call_chat_vlm(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    image_data_url: str,
    use_thinking: bool,
    timeout_seconds: float,
) -> str:
    payload: Dict[str, Any] = {
        "model": model,
        "temperature": 0.2,
        "top_p": 0.95,
        "max_tokens": 2048,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": image_data_url}},
                ],
            },
        ],
    }
    if "nemotron-3.5" in model:
        payload["chat_template_kwargs"] = {"enable_thinking": use_thinking}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        resp = await client.post(f"{base_url}/chat/completions", headers=headers, json=payload)
        if resp.status_code >= 400:
            raise RuntimeError(f"NVIDIA API hatası ({model}, HTTP {resp.status_code}): {resp.text[:260]}")
        data = resp.json()

    msg = data.get("choices", [{}])[0].get("message", {})
    content = msg.get("content") or ""
    if not content and msg.get("reasoning_content"):
        content = msg.get("reasoning_content")
    return content


async def _call_gemini_vision(
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    image_data_url: str,
    timeout_seconds: float,
) -> str:
    if "," not in image_data_url:
        raise ValueError("Geçersiz image_data_url formatı.")
    header, b64_part = image_data_url.split(",", 1)
    mime_type = header.split(";")[0].replace("data:", "").strip() or "image/jpeg"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": user_prompt},
                    {"inlineData": {"mimeType": mime_type, "data": b64_part}},
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }
    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        resp = await client.post(url, params={"key": api_key}, json=payload)
        if resp.status_code >= 400:
            raise RuntimeError(f"Gemini Vision API hatası ({model}, HTTP {resp.status_code}): {resp.text[:260]}")
        data = resp.json()
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts)


async def analyze_photo_with_nvidia(
    image_data_url: str,
    directive: Dict[str, Any],
    photo_sha256: str,
    photo_filename: str,
    timeout_seconds: float = 95.0,
) -> Dict[str, Any]:
    """Run optional OCR pre-pass + primary Nemotron 3.5 Super VL + automatic fallback to Nemotron 3 Nano Omni."""
    cfg = get_nvidia_config()
    if not cfg["configured"]:
        raise RuntimeError(
            "NVIDIA API anahtarı tanımlı değil. Sunucudaki .env dosyasına NVIDIA_PRIMARY_API_KEY ekleyin."
        )

    ocr_tokens = await run_nemotron_ocr(image_data_url)
    ocr_hint = (
        f"\nEk OCR Etiket Okuması (nemotron-ocr-v2): {', '.join(ocr_tokens)}\n"
        if ocr_tokens
        else ""
    )

    steps_list = directive.get("ai_vision_steps") or directive.get("inspection_steps") or []
    anti_rules = directive.get("strict_anti_hallucination_rules") or []
    steps_text = "\n".join(steps_list)
    anti_text = "\n".join(f"- {r}" for r in anti_rules)
    template_dict = directive.get("json_template_to_submit") or directive.get("json_template") or {}
    template_json = json.dumps(template_dict, ensure_ascii=False, indent=2)
    root_character = load_root_character()
    system_prompt = (
        f"{root_character}\n\n"
        "AKTİF GÖREV MODU: Mod A (K2 Görsel Çıkarıcı / Vision API).\n"
        "Yanıt olarak SADECE geçerli bir JSON nesnesi döndür; başka hiçbir açıklama veya markdown ekleme."
    )
    user_prompt = (
        f"Denetim Adımları:\n{steps_text}\n\n"
        f"Sert Kurallar:\n{anti_text}\n"
        f"{ocr_hint}\n"
        f"Doldurulacak JSON Şablonu (photo_path='{photo_filename}', photo_sha256='{photo_sha256}'):\n"
        f"{template_json}"
    )

    used_model = cfg["model"]
    errors: List[str] = []

    if cfg["primary_key"]:
        try:
            content = await _call_chat_vlm(
                base_url=cfg["base_url"],
                api_key=cfg["primary_key"],
                model=cfg["model"],
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                image_data_url=image_data_url,
                use_thinking=False,
                timeout_seconds=min(timeout_seconds, 45.0),
            )
            parsed = _extract_json_block(content)
            parsed["photo_path"] = photo_filename
            parsed["photo_sha256"] = photo_sha256
            return {
                "model": used_model,
                "ocr_tokens": ocr_tokens,
                "vision_payload": parsed,
            }
        except Exception as exc:
            errors.append(f"primary({cfg['model']}): {exc}")

    if cfg["secondary_key"] and cfg["fallback_model"]:
        used_model = cfg["fallback_model"]
        try:
            content = await _call_chat_vlm(
                base_url=cfg["base_url"],
                api_key=cfg["secondary_key"],
                model=cfg["fallback_model"],
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                image_data_url=image_data_url,
                use_thinking=False,
                timeout_seconds=min(timeout_seconds, 30.0),
            )
            parsed = _extract_json_block(content)
            parsed["photo_path"] = photo_filename
            parsed["photo_sha256"] = photo_sha256
            return {
                "model": used_model,
                "fallback_from": errors[0] if errors else None,
                "ocr_tokens": ocr_tokens,
                "vision_payload": parsed,
            }
        except Exception as exc:
            errors.append(f"fallback({cfg['fallback_model']}): {exc}")

    if cfg["gemini_key"]:
        gemini_candidates = [cfg["gemini_model"]]
        if "gemini-flash-lite-latest" not in gemini_candidates:
            gemini_candidates.append("gemini-flash-lite-latest")
        for g_model in gemini_candidates:
            used_model = f"gemini/{g_model}"
            try:
                content = await _call_gemini_vision(
                    api_key=cfg["gemini_key"],
                    model=g_model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    image_data_url=image_data_url,
                    timeout_seconds=min(timeout_seconds, 20.0),
                )
                parsed = _extract_json_block(content)
                parsed["photo_path"] = photo_filename
                parsed["photo_sha256"] = photo_sha256
                return {
                    "model": used_model,
                    "fallback_from": errors[0] if errors else None,
                    "ocr_tokens": ocr_tokens,
                    "vision_payload": parsed,
                }
            except Exception as exc:
                errors.append(f"gemini({g_model}): {exc}")

    raise RuntimeError(" | ".join(errors) if errors else "Vision çağrısı tamamlanamadı.")


ROLE_GUIDES: Dict[str, str] = {
    "alici": (
        "HEDEF KİTLE: ALICI DİLİ.\n"
        "1. İlk bölüm mutlaka '## 1. Sonuç ve Sonraki Adım' olsun.\n"
        "2. Sade, anlaşılır, panik yaratmayan ama hiçbir riski saklamayan Türkçe kullan.\n"
        "3. K1 ölçümü eksikse 'GÜVENLİ' veya 'UYGUN' deme; hangi cihaz ölçümlerinin şart olduğunu net yaz."
    ),
    "eksper": (
        "HEDEF KİTLE: EKSPER DİLİ.\n"
        "1. İlk bölüm mutlaka '## 1. Kanıt, Yöntem ve Ölçüm Özeti' olsun.\n"
        "2. Teknik terminoloji, standart/yönetmelik referansları, K1/K2 kanıt seviyesi ve yöntem etiketlerini açık kullan.\n"
        "3. Görülemeyen kör noktaları ve eksik K1 ölçümlerini ayrı teknik liste olarak belirt."
    ),
    "emlakci": (
        "HEDEF KİTLE: EMLAKÇI DİLİ.\n"
        "1. İlk bölüm mutlaka '## 1. Bekleyen Teyitler ve Paylaşılabilir Özet' olsun.\n"
        "2. Mülk paylaşımı ve saha randevusu için bekleyen kontrolleri kısa, net ve tarafsız maddeler hâlinde yaz.\n"
        "3. Resmi onay, uygunluk sertifikası veya satış garantisi izlenimi verecek hiçbir ifade kullanma."
    ),
}


async def narrate_report_with_ai(
    evaluation: Dict[str, Any],
    report_markdown: str,
    lang: str = "alici",
    level: str = "L2",
    location_stamp: str = "TEST_MODE_LOCATION_UNVERIFIED",
    timeout_seconds: float = 45.0,
) -> Dict[str, Any]:
    """Mod B: Rewrite deterministic evaluation into Alıcı / Eksper / Emlakçı language using Root Character."""
    cfg = get_nvidia_config()
    if not cfg["configured"]:
        raise RuntimeError("Mod B anlatım için NVIDIA veya Gemini API anahtarı tanımlı değil.")

    role_key = lang if lang in ROLE_GUIDES else "alici"
    root_character = load_root_character()
    system_prompt = (
        f"{root_character}\n\n"
        "AKTİF GÖREV MODU: Mod B (Rapor ve Anlatım Dili).\n"
        f"{ROLE_GUIDES[role_key]}\n"
        "DEĞİŞMEZ KURAL: Aşağıdaki deterministik karar kodunu, risk/güvenlik puanını, ölçüm sayılarını "
        "ve bulgu listesini ASLA değiştirme, yeni ölçüm uydurma. Em-dash (—) veya emoji kullanma. "
        "Kısa, düzenli Markdown olarak yanıt ver."
    )
    user_prompt = (
        f"Rapor Seviyesi: {level}\n"
        f"Konum Damgası: {location_stamp}\n"
        f"Deterministik Değerlendirme JSON:\n{json.dumps(evaluation, ensure_ascii=False, indent=2)}\n\n"
        f"Referans Deterministik Rapor:\n{report_markdown}"
    )

    errors: List[str] = []

    # 1. Metin için önce Gemini Flash (hızlı ve doğrudan Türkçe uyumlu), yoksa NVIDIA metin
    if cfg["gemini_key"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{cfg['gemini_model']}:generateContent"
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.2},
        }
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                resp = await client.post(url, params={"key": cfg["gemini_key"]}, json=payload)
                if resp.status_code >= 400:
                    raise RuntimeError(f"Gemini Mod B HTTP {resp.status_code}: {resp.text[:200]}")
                data = resp.json()
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return {"model": f"gemini/{cfg['gemini_model']}", "lang": role_key, "markdown": text}
        except Exception as exc:
            errors.append(f"gemini: {exc}")

    if cfg["primary_key"]:
        payload = {
            "model": cfg["model"],
            "temperature": 0.2,
            "max_tokens": 1600,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": False},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Authorization": f"Bearer {cfg['primary_key']}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                resp = await client.post(f"{cfg['base_url']}/chat/completions", headers=headers, json=payload)
                if resp.status_code >= 400:
                    raise RuntimeError(f"NVIDIA Mod B HTTP {resp.status_code}: {resp.text[:200]}")
                data = resp.json()
            text = (data.get("choices", [{}])[0].get("message", {}).get("content") or "").strip()
            if text:
                return {"model": cfg["model"], "lang": role_key, "markdown": text}
        except Exception as exc:
            errors.append(f"nvidia: {exc}")

    raise RuntimeError(" | ".join(errors) if errors else "Mod B anlatım üretilemedi.")
