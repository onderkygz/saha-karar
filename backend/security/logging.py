"""PII maskeli yapılandırılmış log (F1 adım 7)."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any, Dict

logger = logging.getLogger("saha_karar.security")

# PII desenleri
PII_PATTERNS = [
    (re.compile(r"\b\d{11}\b"), "***TC***"),  # TC Kimlik No
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"), "***EMAIL***"),  # E-posta
    (re.compile(r"\b(?:\d[ -]*?){13,16}\b"), "***KART***"),  # Kredi kartı
]


def mask_pii(text: str) -> str:
    """Metindeki PII verilerini maskeler."""
    masked = text
    for pattern, replacement in PII_PATTERNS:
        masked = pattern.sub(replacement, masked)
    return masked


def log_event(event_type: str, details: Dict[str, Any], user_id: int = None) -> None:
    """Yapılandırılmış JSON log yazar (PII maskeli)."""
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event_type,
        "user_id": user_id,
        "details": {k: mask_pii(str(v)) for k, v in details.items()},
    }
    logger.info(json.dumps(log_entry, ensure_ascii=False))
