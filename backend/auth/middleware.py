"""İstek sınırı (rate limit) ara katmanı (F1).

slowapi + ``limits`` arka ucu ile path bazlı sınırlama:
  - /api/v1/auth/*       : dakikada 5 istek (kayıt, giriş, 2FA, şifre sıfırlama)
  - .../vision/*         : dakikada 20 istek (NVIDIA Vision tarama uçları)

CORS zaten ``app.py`` içinde yapılandırıldığı zaman buraya dokunulmaz.
"""

from __future__ import annotations

import re
from typing import Callable, Optional

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from limits import RateLimitItemPerMinute
from starlette.middleware.base import BaseHTTPMiddleware
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from slowapi.wrappers import Limit

# Tek Limiter örneği, uygulama genelinde paylaşılır.
limiter = Limiter(key_func=get_remote_address)

AUTH_LIMIT = "5/minute"
VISION_LIMIT = "20/minute"


def init_rate_limiting(app: FastAPI) -> None:
    """slowapi Limiter'ını ``app.state.limiter`` olarak kaydeder ve 429 hata işleyicisini ekler."""
    app.state.limiter = limiter

    async def _rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> Response:
        return JSONResponse(
            status_code=429,
            content={"detail": "Çok fazla istek gönderdiniz. Kısa bir süre sonra tekrar deneyin."},
            headers={"Retry-After": "60"},
        )

    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


def _parse_limit(limit_value: str):
    """'5/minute' gibi bir dizeyi limits.RateLimitItem örneğine çevirir."""
    match = re.match(r"^(\d+)/minute$", limit_value.strip().lower())
    if not match:
        raise ValueError(f"Geçersiz rate limit biçimi: {limit_value}")
    return RateLimitItemPerMinute(int(match.group(1)), 1)


def check_rate_limit(request: Request, limit_value: Optional[str] = None) -> None:
    """slowapi tabanlı istek sınırı kontrolü.

    Aşım durumunda ``RateLimitExceeded`` fırlatır (429 yakalanır ve yanıtlandırılır).
    ``limit_value`` verilmezse istek yolundan otomatik türetilir.
    """
    if limit_value is None:
        path = request.url.path
        if path.startswith("/api/v1/auth/"):
            limit_value = AUTH_LIMIT
        elif "/vision/" in path:
            limit_value = VISION_LIMIT
        else:
            return  # Sınırlanmamış yol
    key = get_remote_address(request)
    scope = f"{request.url.path}:{request.method}"
    item = _parse_limit(limit_value)
    if not limiter.limiter.hit(item, key, scope):
        limit_obj = Limit(
            item,
            key_func=get_remote_address,
            scope=scope,
            per_method=False,
            methods=None,
            error_message=None,
            exempt_when=None,
            cost=1,
            override_defaults=True,
        )
        raise RateLimitExceeded(limit_obj)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Yol bazlı istek sınırı middleware'ı (slowapi arka ucu)."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            check_rate_limit(request)
        except RateLimitExceeded:
            return JSONResponse(
                status_code=429,
                content={"detail": "Çok fazla istek gönderdiniz. Kısa bir süre sonra tekrar deneyin."},
                headers={"Retry-After": "60"},
            )
        return await call_next(request)
