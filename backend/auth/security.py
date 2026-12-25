"""JWT, şifre hashleme (argon2id) ve token üretimi (F1 kimlik doğrulama katmanı).

Tüm yapılandırma değerleri backend/.env dosyasından okunur (.env.example'de
varsayılan değerler belgelenmiştir).
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt

SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

_ph = PasswordHasher()


def hash_password(password: str) -> str:
    """Düz şifreyi argon2id ile hashler ve hash dizesi döner."""
    return _ph.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Düz şifreyi argon2 hash ile karşılaştırır. Eşleşme yoksa False."""
    try:
        _ph.verify(hashed, plain)
        return True
    except VerifyMismatchError:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Erişim JWT'i üretir (varsayılan süre: ACCESS_TOKEN_EXPIRE_MINUTES)."""
    to_encode: dict[str, Any] = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    """Yenileme JWT'i üretir (süre: REFRESH_TOKEN_EXPIRE_DAYS)."""
    to_encode: dict[str, Any] = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    """JWT'i çözer ve payload sözlüğü döner. Süresi dolmuş/geçersizse hata fırlatır."""
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])


def create_token_pair(user_id: str, email: str, role: str) -> dict:
    """Access + refresh token çifti üretir."""
    subject: dict[str, Any] = {"sub": str(user_id), "email": email, "role": role}
    access_token = create_access_token(subject)
    refresh_token = create_refresh_token(subject)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
