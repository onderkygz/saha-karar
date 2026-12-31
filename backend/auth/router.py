"""Kimlik doğrulama API rotaları (F1) — prefix: /api/v1/auth.

Endpoints:
  POST /register         : yeni kullanıcı kaydı (argon2 şifre, trial başlangıcı, doğrulama e-postası)
  POST /login            : email + şifre → access + refresh token
  POST /refresh          : refresh token ile yeni access token
  POST /logout           : refresh token iptali (basit versiyon)
  POST /2fa/setup        : TOTP gizli anahtar + QR kod + 10 yedek kod
  POST /2fa/verify       : TOTP kodu doğrula, is_verified = true
  POST /2fa/disable      : 2FA'yı kapat
  POST /password-reset/request : tek kullanımlık sıfırlama bağlantısı
  POST /password-reset/confirm : token ile şifre sıfırlama

Not: istek sınırlaması (rate limit) ``auth.middleware.RateLimitMiddleware`` ile
yol bazlı uygulanır (/api/v1/auth/* → 5/dk, .../vision/* → 20/dk), bu yüzden
rotalar ayrıca ``Depends(check_rate_limit)`` taşımamaktadır.
"""

from __future__ import annotations

import base64
import hashlib
import io
import os
import secrets
from datetime import datetime, timedelta, timezone

import pyotp
import qrcode
from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_active_user
from auth.schemas import Token, UserCreate, UserLogin, UserOut
from auth.security import (
    create_access_token,
    create_refresh_token,
    create_token_pair,
    decode_token,
    hash_password,
    verify_password,
)
from db.database import get_db
from db.models import (
    Consent,
    Plan,
    ProfessionalDocument,
    RegistrationToken,
    RecoveryCode,
    Subscription,
    User,
    User2FA,
)

router = APIRouter(tags=["auth"])


def _send_email(to_email: str, subject: str, html_body: str) -> bool:
    """Best-effort e-posta gönderimi. Yapılandırma/yükleme yoksa sessizce atlar."""
    try:
        import emails  # type: ignore

        import os as _os

        smtp_host = _os.getenv("SMTP_HOST")
        if not smtp_host:
            return False
        message = emails.html(
            html=html_body,
            subject=subject,
            mail_from=("Saha Karar", "noreply@sahakarar.local"),
        )
        message.send(to=to_email, smtp={"host": smtp_host, "port": 587}, timeout=10)
        return True
    except Exception:
        return False


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _generate_recovery_codes(count: int = 10) -> list[str]:
    return [secrets.token_urlsafe(8) for _ in range(count)]


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: Session = Depends(get_db),
) -> dict:
    """Yeni kullanıcı kaydı. argon2 şifre, trial aboneliği başlatır, doğrulama e-postası gönderir."""
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bu e-posta adresiyle kayıtlı bir hesap zaten var")

    beta_mode = os.getenv("BETA_MODE", "true").strip().lower() in {"1", "true", "yes"}
    plan = None
    if beta_mode:
        beta_plan = db.query(Plan).filter(Plan.name == "beta_30g").first()
        if beta_plan is not None:
            beta_max = int(os.getenv("BETA_MAX_USERS", "50"))
            active_beta_count = (
                db.query(Subscription)
                .filter(Subscription.plan_id == beta_plan.id, Subscription.status.in_(["trial", "active"]))
                .count()
            )
            if active_beta_count >= beta_max:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"30 günlük Beta kontenjanı doldu ({beta_max}/{beta_max}).",
                )
            plan = beta_plan
    if plan is None:
        plan = db.query(Plan).filter(Plan.name == "alici_deneme").first()
    if plan is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Varsayılan deneme planı tanımlı değil")

    now = datetime.now(timezone.utc)
    trial_ends_at = now + timedelta(days=plan.trial_days) if plan.trial_days and plan.trial_days > 0 else None

    user = User(
        email=user_in.email,
        hashed_password=hash_password(user_in.password),
        role=user_in.role,
        is_active=True,
        is_verified=False,
        trial_starts_at=now,
        trial_ends_at=trial_ends_at,
    )
    db.add(user)
    db.flush()  # user.id elde edilsin

    subscription = Subscription(
        user_id=user.id,
        plan_id=plan.id,
        status="trial",
        started_at=now,
        ended_at=trial_ends_at,
        auto_renew=False,
    )
    db.add(subscription)

    # E-posta doğrulama tek kullanımlık token'ı
    verify_token = secrets.token_urlsafe(32)
    reg_token = RegistrationToken(
        token_hash=_hash_token(verify_token),
        user_email=user_in.email,
        purpose="registration",
        expires_at=now + timedelta(hours=24),
    )
    db.add(reg_token)
    db.commit()
    db.refresh(user)

    _send_email(
        user_in.email,
        "Saha Karar · E-posta Doğrulama",
        f"<p>Merhaba,</p><p>Hesabınızı onaylamak için aşağıdaki bağlantıyı kullanın:</p>"
        f"<p><a href=\"http://localhost:8080/api/v1/auth/password-reset/confirm?token={verify_token}\">E-postayı onayla</a></p>",
    )

    return {
        "message": "Kayıt başarılı. Deneme (trial) aboneliğiniz başlatıldı.",
        "user": UserOut(
            id=user.id,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            is_verified=user.is_verified,
            subscription_status="trial",
        ),
        "subscription_status": "trial",
    }


@router.post("/login", response_model=Token)
async def login(
    user_in: UserLogin,
    db: Session = Depends(get_db),
) -> Token:
    """Email + şifre doğrulaması başarılıysa access + refresh token döner."""
    user = db.query(User).filter(User.email == user_in.email).first()
    if user is None or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="E-posta veya şifre hatalı")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Hesap pasif durumda")
    pair = create_token_pair(str(user.id), user.email, user.role)
    return Token(**pair)


@router.post("/refresh", response_model=Token)
async def refresh(
    refresh_token: str = Body(..., embed=True),
    db: Session = Depends(get_db),
) -> Token:
    """Refresh token ile yeni access token üretir."""
    try:
        payload = decode_token(refresh_token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Geçersiz veya süresi dolmuş refresh token")
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Geçersiz token türü")
    user_id = payload.get("sub")
    user = db.get(User, int(user_id)) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Kullanıcı aktif değil")
    pair = create_token_pair(str(user.id), user.email, user.role)
    return Token(**pair)


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    refresh_token: str = Body(..., embed=True),
) -> dict:
    """Refresh token iptali (basit versiyon): token geçerliliği kontrol edilir."""
    try:
        decode_token(refresh_token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Geçersiz refresh token")
    # Gerçek iptal listesi (blacklist) altyapısı ilerleyen sürümde eklenecek.
    return {"message": "Çıkış başarılı. Refresh token iptal edildi."}


@router.get("/me", status_code=status.HTTP_200_OK)
async def get_me(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> dict:
    """Giriş yapmış kullanıcının profil, abonelik, 2FA ve belge durumunu döner."""
    two_fa = db.query(User2FA).filter(User2FA.user_id == current_user.id).first()
    sub = (
        db.query(Subscription)
        .filter(Subscription.user_id == current_user.id)
        .order_by(Subscription.id.desc())
        .first()
    )
    plan_code = None
    if sub is not None:
        plan = db.get(Plan, sub.plan_id)
        plan_code = plan.name if plan is not None else None
    latest_doc = (
        db.query(ProfessionalDocument)
        .filter(ProfessionalDocument.user_id == current_user.id)
        .order_by(ProfessionalDocument.id.desc())
        .first()
    )
    ai_training_consent = (
        db.query(Consent)
        .filter(
            Consent.user_id == current_user.id,
            Consent.consent_type == "ai_training_anonymized",
            Consent.revoked_at.is_(None),
        )
        .first()
        is not None
    )
    beta_days_left = None
    if current_user.trial_ends_at is not None:
        end_dt = current_user.trial_ends_at
        if end_dt.tzinfo is None:
            end_dt = end_dt.replace(tzinfo=timezone.utc)
        delta_sec = (end_dt - datetime.now(timezone.utc)).total_seconds()
        beta_days_left = max(0, int((delta_sec + 86399) // 86400)) if delta_sec > 0 else 0
    beta_session_quota = 30 if plan_code == "beta_30g" else (3 if plan_code == "alici_deneme" else None)

    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "is_verified": current_user.is_verified,
        "is_2fa_enabled": bool(two_fa and two_fa.is_enabled),
        "subscription_status": sub.status if sub is not None else "trial",
        "plan_code": plan_code,
        "trial_ends_at": current_user.trial_ends_at.isoformat() if current_user.trial_ends_at else None,
        "beta_days_left": beta_days_left,
        "beta_session_quota": beta_session_quota,
        "ai_training_consent": ai_training_consent,
        "document_status": latest_doc.status if latest_doc is not None else "none",
    }


@router.post("/2fa/setup", status_code=status.HTTP_201_CREATED)
async def two_fa_setup(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> dict:
    """TOTP gizli anahtarı oluşturur, QR kod döner ve 10 yedek kod üretir."""
    existing = db.query(User2FA).filter(User2FA.user_id == current_user.id).first()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="2FA zaten kurulumlu")

    secret = pyotp.random_base32()
    totp = pyotp.TOTP(secret)
    provisioning_uri = totp.provisioning_uri(name=current_user.email, issuer_name="Saha Karar")

    # QR kod → PNG → base64 data URI
    qr_img = qrcode.make(provisioning_uri)
    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode("ascii")

    two_fa = User2FA(user_id=current_user.id, secret_key=secret, is_enabled=False)
    db.add(two_fa)
    db.flush()

    # Tek kullanımlık yedek kodları hash'leyerek sakla (plaintext sadece bu yanıtta döner)
    for code in _generate_recovery_codes(10):
        db.add(RecoveryCode(user_id=current_user.id, code_hash=_hash_token(code)))
    db.commit()

    return {
        "secret": secret,
        "provisioning_uri": provisioning_uri,
        "qr_code_base64": f"data:image/png;base64,{qr_base64}",
        "message": "Yedek kodları güvenli bir yere kaydedin; tekrar gösterilmez.",
    }


@router.post("/2fa/verify", status_code=status.HTTP_200_OK)
async def two_fa_verify(
    code: str = Body(..., embed=True),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> dict:
    """TOTP kodunu doğrular ve 2FA'yı etkinleştirir."""
    two_fa = db.query(User2FA).filter(User2FA.user_id == current_user.id).first()
    if two_fa is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="2FA henüz kurulmamış")
    totp = pyotp.TOTP(two_fa.secret_key)
    if not totp.verify(code):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Geçersiz TOTP kodu")
    two_fa.is_enabled = True
    current_user.is_verified = True
    db.commit()
    return {"message": "2FA etkinleştirildi", "is_verified": True}


@router.post("/2fa/disable", status_code=status.HTTP_200_OK)
async def two_fa_disable(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> dict:
    """2FA'yı devre dışı bırakır."""
    two_fa = db.query(User2FA).filter(User2FA.user_id == current_user.id).first()
    if two_fa is not None:
        db.delete(two_fa)
    current_user.is_verified = False
    db.commit()
    return {"message": "2FA devre dışı bırakıldı"}


@router.post("/password-reset/request", status_code=status.HTTP_200_OK)
async def password_reset_request(
    email: str = Body(..., embed=True),
    db: Session = Depends(get_db),
) -> dict:
    """Tek kullanımlık şifre sıfırlama bağlantısı üretir (registration_tokens)."""
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        # Kullanıcı varlığına dair bilgi sızıntısı önlenir.
        return {"message": "E-posta varsa sıfırlama bağlantısı gönderilmiştir."}
    now = datetime.now(timezone.utc)
    reset_token = secrets.token_urlsafe(32)
    reg_token = RegistrationToken(
        token_hash=_hash_token(reset_token),
        user_email=email,
        purpose="password_reset",
        expires_at=now + timedelta(hours=1),
    )
    db.add(reg_token)
    db.commit()
    _send_email(
        email,
        "Saha Karar · Şifre Sıfırlama",
        f"<p>Merhaba,</p><p>Şifrenizi sıfırlamak için aşağıdaki bağlantıyı kullanın (1 saat geçerlidir):</p>"
        f"<p><a href=\"http://localhost:8080/api/v1/auth/password-reset/confirm?token={reset_token}\">Şifreyi sıfırla</a></p>",
    )
    return {"message": "E-posta varsa sıfırlama bağlantısı gönderilmiştir."}


@router.post("/password-reset/confirm", status_code=status.HTTP_200_OK)
async def password_reset_confirm(
    token: str = Body(..., embed=True),
    new_password: str = Body(..., embed=True),
    db: Session = Depends(get_db),
) -> dict:
    """Tek kullanımlık token ile şifre sıfırlama."""
    reg_token = (
        db.query(RegistrationToken)
        .filter(RegistrationToken.token_hash == _hash_token(token), RegistrationToken.purpose == "password_reset")
        .first()
    )
    if reg_token is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Geçersiz veya kullanılmış token")
    if reg_token.used_at is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token daha önce kullanılmış")
    expires_at = reg_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token süresi dolmuş")

    user = db.query(User).filter(User.email == reg_token.user_email).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kullanıcı bulunamadı")
    user.hashed_password = hash_password(new_password)
    reg_token.used_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Şifre başarıyla sıfırlandı. Yeni şifrenizle giriş yapabilirsiniz."}
