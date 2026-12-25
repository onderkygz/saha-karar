"""F1 veritabanı katmanı — SQLAlchemy 2.0 modelleri + session altyapısı."""

from .base import Base, engine, SessionLocal, get_db
from .database import SessionLocal as _SessionLocal, get_db as _get_db  # noqa: F401  (re-export, database.py kaynak)
from .models import (  # noqa: F401
    AuditLog,
    Consent,
    EvidenceK1,
    EvidenceK2,
    Payment,
    Photo,
    Plan,
    ProfessionalDocument,
    RecoveryCode,
    RegistrationToken,
    Report,
    Session,
    Subscription,
    User,
    User2FA,
)

__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
    "User",
    "User2FA",
    "RecoveryCode",
    "Plan",
    "Subscription",
    "Payment",
    "RegistrationToken",
    "ProfessionalDocument",
    "Session",
    "Photo",
    "EvidenceK1",
    "EvidenceK2",
    "Report",
    "AuditLog",
    "Consent",
]
