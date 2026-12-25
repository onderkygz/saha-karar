"""Kimlik doğrulama Pydantic şemaları (F1)."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="En az 8 karakter")
    role: str = Field(default="alici", pattern="^(alici|emlakci|eksper|admin)$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    is_verified: bool
    subscription_status: str

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    password: Optional[str] = Field(default=None, min_length=8, description="Yeni şifre (en az 8 karakter)")
    is_active: Optional[bool] = None
    role: Optional[str] = Field(default=None, pattern="^(alici|emlakci|eksper|admin)$")
