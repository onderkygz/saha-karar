"""SQLAlchemy 2.0 declarative base, engine ve session ayarları (F1 veritabanı katmanı)."""

from __future__ import annotations

import os
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# backend/.env dosyasını yükle (bu dosya backend/db/base.py'dir)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))          # .../backend/db
BACKEND_DIR = os.path.dirname(BASE_DIR)                         # .../backend
load_dotenv(os.path.join(BACKEND_DIR, ".env"))


class Base(DeclarativeBase):
    """Tüm SQLAlchemy modellerinin ortak declarative base'ı."""
    pass


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://localhost/saha_karar",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator:
    """FastAPI dependency (yield-based): istek boyu veritabanı oturumu sağlar ve kapatır."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
