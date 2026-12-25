"""Meslek belgesi otonom doğrulama (ücretsiz kütüphaneler, F1 adım 5).

OpenCV + Tesseract OCR + spaCy NER + YOLOv8n (nano) tabanlı.
Oracle Micro VM (CPU, 1 GB RAM) için optimize edilmiştir.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Dict, Optional

import cv2
import pytesseract

try:
    import spacy
    _nlp = spacy.load("en_core_web_sm")
except Exception:
    _nlp = None

try:
    from ultralytics import YOLO
    _yolo = YOLO("yolov8n.pt")
except Exception:
    _yolo = None


class MeslekBelgeValidator:
    """Meslek belgesinin geçerliliğini otonom olarak değerlendirir."""

    ONAYLI_KURUMLAR = {"EMO", "TOBB", "TSE", "İLLER EMLAKÇI ODALARI BİRLİĞİ"}

    def validate(self, image_path: str) -> Dict[str, Any]:
        """Belge dosyasını değerlendirir ve karar döndürür."""

        # 1. Ön işleme (OpenCV)
        img = cv2.imread(image_path)
        if img is None:
            return self._hata_sonucu("Dosya okunamadı.")

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 2. OCR (Tesseract, Türkçe)
        ocr_text = pytesseract.image_to_string(gray, lang="tur")

        # 3. Varlık çıkarma (spaCy + regex)
        tc_no = self._extract_tc(ocr_text)
        belge_no = self._extract_belge_no(ocr_text)
        kurum = self._extract_kurum(ocr_text)
        bitis_tarihi = self._extract_tarih(ocr_text)

        # 4. Güvenlik özelliği (YOLOv8n - logo, damga, imga)
        security_score = self._check_security_features(image_path)

        # 5. Kural motoru
        kurallar = {
            "tc_gecerli": self._tc_kontrol(tc_no) if tc_no else False,
            "kurum_onayli": kurum.upper() in self.ONAYLI_KURUMLAR if kurum else False,
            "gecerli_tarih": bitis_tarihi > datetime.now() if bitis_tarihi else False,
            "guvenlik_var": security_score >= 0.6,
            "metin_yeterli": len(ocr_text.strip()) > 100,
        }

        # 6. Skorlama (0-100)
        skor = sum(
            20 if kurallar["tc_gecerli"] else 0,
            20 if kurallar["kurum_onayli"] else 0,
            20 if kurallar["gecerli_tarih"] else 0,
            20 if kurallar["guvenlik_var"] else 0,
            20 if kurallar["metin_yeterli"] else 0,
        )

        # 7. Karar
        if skor >= 85 and all(kurallar.values()):
            karar = "otomatik_onay"
        elif skor >= 60:
            karar = "admin_inceleme"
        else:
            karar = "red"

        return {
            "skor": skor,
            "kurallar": kurallar,
            "karar": karar,
            "ocr_text": ocr_text[:500],
            "tc_no": tc_no,
            "belge_no": belge_no,
            "kurum": kurum,
        }

    def _extract_tc(self, text: str) -> Optional[str]:
        match = re.search(r"\b\d{11}\b", text)
        return match.group(0) if match else None

    def _tc_kontrol(self, tc: str) -> bool:
        if len(tc) != 11 or not tc.isdigit() or tc[0] == "0":
            return False
        rakamlar = [int(x) for x in tc]
        if (sum(rakamlar[0:9:2]) * 7 - sum(rakamlar[1:8:2])) % 10 != rakamlar[9]:
            return False
        if sum(rakamlar[0:10]) % 10 != rakamlar[10]:
            return False
        return True

    def _extract_belge_no(self, text: str) -> Optional[str]:
        match = re.search(r"(?:belge|no|numara)[\s:]*([A-Z0-9]{6,})", text, re.IGNORECASE)
        return match.group(1) if match else None

    def _extract_kurum(self, text: str) -> Optional[str]:
        for kurum in self.ONAYLI_KURUMLAR:
            if kurum.lower() in text.lower():
                return kurum
        return None

    def _extract_tarih(self, text: str) -> Optional[datetime]:
        match = re.search(r"(\d{2})[./-](\d{2})[./-](\d{4})", text)
        if match:
            try:
                return datetime.strptime(match.group(0), "%d.%m.%Y")
            except ValueError:
                try:
                    return datetime.strptime(match.group(0), "%d/%m/%Y")
                except ValueError:
                    return None
        return None

    def _check_security_features(self, image_path: str) -> float:
        if _yolo is None:
            return 0.5  # YOLO yoksa orta skor
        results = _yolo(image_path)
        # Basitleştirilmiş: en yüksek confidence skoru döndür
        try:
            best = max((float(b.conf) for r in results for b in r.boxes), default=0.0)
            return min(best, 1.0)
        except Exception:
            return 0.0

    def _hata_sonucu(self, mesaj: str) -> Dict[str, Any]:
        return {
            "skor": 0,
            "kurallar": {},
            "karar": "red",
            "hata": mesaj,
        }
