"""Kimlik doğrulama ve yetki FastAPI dependency'leri (F1).

- get_current_user: JWT'ten user_id'yi çıkarır, DB'de kullanıcıyı bulur, pasifse 401.
- get_current_active_user: is_active == True garanti eder.
- require_role(allowed_roles): rol filtresi, yoksa 403.
- require_subscription(allowed_statuses): abonelik durumu filtresi, yoksa 403.
- require_professional_document_approved: mesleki belge 'onaylandi' kontrolü, yoksa 403.
- check_rate_limit: slowapi tabanlı istek sınırı kontrolü.
"""

from __future__ import annotations

from typing import Callable, List, Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from auth.middleware import check_rate_limit as _middleware_check_rate_limit
from auth.security import decode_token
from db.database import get_db
from db.models import ProfessionalDocument, Subscription, User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """JWT'ten user_id'yi çıkarır, DB'de kullanıcıyı bulur; yoksa/pasifse 401."""
    try:
        payload = decode_token(token)
    except Exception:  # JWTError (süresi dolmuş dahil) ve çözümleme hataları
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz veya süresi dolmuş kimlik doğrulama token'ı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id: Optional[str] = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token içinde kullanıcı kimliği (sub) yok",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        user = db.get(User, int(user_id))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz kullanıcı kimliği biçimi",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı bulunamadı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı hesabı pasif",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    """is_active == True kontrolü (get_current_user zaten zorunlu kalarak taahhüt eder)."""
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı hesabı pasif",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_role(allowed_roles: List[str]) -> Callable:
    """Verilen rollerden biriyle eşleşme zorunluluğu kılar; yoksa 403."""

    def dependency(user: User = Depends(get_current_active_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu işlem için yetkiniz bulunmamaktadır",
            )
        return user

    return dependency


def require_subscription(allowed_statuses: List[str]) -> Callable:
    """Kullanıcının en güncel aboneliğinin status'u allowed_statuses içinde olmalı; yoksa 403."""

    def dependency(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)) -> User:
        sub = (
            db.query(Subscription)
            .filter(Subscription.user_id == user.id)
            .order_by(Subscription.started_at.desc())
            .first()
        )
        current_status = sub.status if sub is not None else "none"
        if current_status not in allowed_statuses:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu işlem için geçerli bir aboneliğiniz bulunmamaktadır",
            )
        return user

    return dependency


def require_professional_document_approved(
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> User:
    """Kullanıcının en son mesleki belgesinin status'u 'onaylandi' olmalı; yoksa 403."""
    doc = (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.user_id == user.id)
        .order_by(ProfessionalDocument.created_at.desc())
        .first()
    )
    if doc is None or doc.status != "onaylandi":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Mesleki belgeniz onaylanmadığı için işlem engellenmiştir",
        )
    return user


def check_rate_limit(request: Request) -> None:
    """slowapi tabanlı istek sınırı kontrolü (FastAPI uyumlu dependency).

    ``middleware.init_rate_limiting(app)`` ile başlatılmış slowapi Limiter'ını
    kullanır. Yol bazlı sınır: /api/v1/auth/* → 5/dk, .../vision/* → 20/dk.
    Rotalarda ``Depends(check_rate_limit)`` ile çağrılabilir; ayrıca
    ``auth.middleware.RateLimitMiddleware`` tüm uygun yollar için zaten bu
    sınırı uyguladığı zaman rotalara ek bir ``Depends`` gerekmez.
    """
    _middleware_check_rate_limit(request)
    return None
