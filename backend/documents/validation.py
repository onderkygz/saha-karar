"""Belge doğrulama katmanı (F1) — ücretsiz kütüphanelerle.

Kullanılan kütüphaneler (tümü isteğe bağlı, eksikse degraded çalışır):
  - OpenCV (cv2): görsel/PDF okunabilirliği ve temel analiz
  - Tesseract (pytesseract): OCR metin çıkarma
  - spaCy: profesyonel belge anahtar kelime / varlık tespiti (NER)
  - YOLOv8n (ultralytics): belge/form tespiti
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Dict, List

_MIN_OCR_WORDS = int(os.getenv("DOC_VALIDATION_MIN_OCR_WORDS", "3"))

# İsteğe bağlı bağımlılıklar — import hatası durumunda degraded mod
try:  # OpenCV
    import cv2  # type: ignore

    _CV2_AVAILABLE = True
except Exception:  # pragma: no cover - ortama bağlı
    cv2 = None  # type: ignore
    _CV2_AVAILABLE = False

try:  # Tesseract OCR
    import pytesseract  # type: ignore

    _TESSERACT_AVAILABLE = True
except Exception:  # pragma: no cover - ortama bağlı
    pytesseract = None  # type: ignore
    _TESSERACT_AVAILABLE = False

try:  # spaCy NER
    import spacy  # type: ignore

    _SPACY_AVAILABLE = True
except Exception:  # pragma: no cover - ortama bağlı
    spacy = None  # type: ignore
    _SPACY_AVAILABLE = False

try:  # YOLOv8n nesne tespiti
    from ultralytics import YOLO  # type: ignore

    _YOLO_AVAILABLE = True
except Exception:  # pragma: no cover - ortama bağlı
    YOLO = None  # type: ignore
    _YOLO_AVAILABLE = False

_ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
_ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "application/pdf"}

_PROFESSIONAL_KEYWORDS = (
    "elektrik",
    "tesisat",
    "rapor",
    "muayene",
    "kontrol",
    "standart",
    "topraklama",
    "otomatik",
    "panel",
    "priz",
    "sayac",
    "guvenlik",
)


@dataclass
class ValidationResult:
    valid: bool
    checks: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)


def _write_temp_file(file_bytes: bytes, suffix: str) -> str:
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file_bytes)
        return tmp.name


def _opencv_readable(file_bytes: bytes, ext: str) -> bool:
    if not _CV2_AVAILABLE or ext not in {".jpg", ".jpeg", ".png"}:
        return False
    tmp = _write_temp_file(file_bytes, ext)
    try:
        img = cv2.imread(tmp)
        return img is not None
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def _tesseract_text(file_bytes: bytes, ext: str) -> str:
    if not _TESSERACT_AVAILABLE or ext not in {".jpg", ".jpeg", ".png", ".pdf"}:
        return ""
    tmp = _write_temp_file(file_bytes, ext)
    try:
        return pytesseract.image_to_string(tmp, lang="tur+eng") or ""
    except Exception:
        return ""
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def _spacy_entities(text: str) -> List[str]:
    if not _SPACY_AVAILABLE or not text.strip():
        return []
    try:
        nlp = spacy.load("tr_core_news_sm")
    except Exception:
        try:
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            return []
    doc = nlp(text[:2000])
    return [ent.text for ent in doc.ents]


def _yolo_detect_document(file_bytes: bytes, ext: str) -> bool:
    if not _YOLO_AVAILABLE or ext not in {".jpg", ".jpeg", ".png"}:
        return False
    tmp = _write_temp_file(file_bytes, ext)
    try:
        model = YOLO("yolov8n.pt")
        results = model(tmp, verbose=False)
        for r in results:
            for box in r.boxes:
                names = r.names
                cls = int(box.cls[0]) if hasattr(box.cls, "__getitem__") else int(box.cls)
                if names.get(cls, "").lower() in {"book", "paper", "document"}:
                    return True
        return False
    except Exception:
        return False
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def validate_document(
    file_bytes: bytes,
    filename: str,
    mime_type: str,
) -> ValidationResult:
    """Belge dosyasını doğrulur.

    Kontroller:
      1. Uzantı ve MIME türü (JPEG/PNG/PDF)
      2. OpenCV ile okunabilirlik (görseller)
      3. Tesseract OCR metin yeterliliği
      4. spaCy profesyonel varlık tespiti
      5. YOLOv8n belge/form tespiti
    """
    errors: List[str] = []
    checks: Dict[str, Any] = {}

    ext = Path(filename).suffix.lower()
    checks["extension"] = ext
    checks["mime_type"] = mime_type

    # 1. Format / MIME kontrolü
    if ext not in _ALLOWED_EXTENSIONS:
        errors.append("Desteklenmeyen dosya uzantısı (JPEG/PNG/PDF gerekir).")
    checks["extension_ok"] = ext in _ALLOWED_EXTENSIONS

    if mime_type not in _ALLOWED_MIME_TYPES:
        errors.append("Desteklenmeyen MIME türü.")
    checks["mime_ok"] = mime_type in _ALLOWED_MIME_TYPES

    # 2. OpenCV okunabilirlik
    checks["opencv_available"] = _CV2_AVAILABLE
    if _CV2_AVAILABLE:
        checks["opencv_readable"] = _opencv_readable(file_bytes, ext)
        if ext in {".jpg", ".jpeg", ".png"} and not checks["opencv_readable"]:
            errors.append("Görsel içeriği çözümlenemedi.")

    # 3. Tesseract OCR
    ocr_text = _tesseract_text(file_bytes, ext)
    checks["tesseract_available"] = _TESSERACT_AVAILABLE
    checks["ocr_word_count"] = len(ocr_text.split())
    if _TESSERACT_AVAILABLE and checks["ocr_word_count"] < _MIN_OCR_WORDS:
        errors.append("OCR ile yeterli metin çıkarılamadı (belge bozuk olabilir).")

    # 4. spaCy profesyonel varlık tespiti
    checks["spacy_available"] = _SPACY_AVAILABLE
    entities = _spacy_entities(ocr_text)
    checks["spacy_entities"] = entities
    checks["professional_keyword_hits"] = [
        kw for kw in _PROFESSIONAL_KEYWORDS if kw in ocr_text.lower()
    ]

    # 5. YOLOv8n belge tespiti
    checks["yolo_available"] = _YOLO_AVAILABLE
    checks["yolo_document_detected"] = _yolo_detect_document(file_bytes, ext)

    valid = len(errors) == 0
    return ValidationResult(valid=valid, checks=checks, errors=errors)
