"""Zamanlanmış işler: bekletme ve üyelik süresi kontrolü (F1 adım 5)."""

from __future__ import annotations

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from documents.retention import run_retention_job
from db.database import SessionLocal
from db.models import Subscription
from datetime import datetime, timezone


scheduler = BackgroundScheduler()


def retention_job() -> None:
    """Her gece 02:00'de çalışır. Bekletme politikasına göre belgeleri siler."""

    silinen = run_retention_job()
    if silinen:
        print(f"[retention_job] {len(silinen)} belge silindi: {silinen}")


def membership_expiry_check() -> None:
    """Her gün çalışır. Süresi dolan abonelikleri 'expired' yapar."""

    db = SessionLocal()
    try:
        simdi = datetime.now(timezone.utc)
        docs = db.query(Subscription).filter(Subscription.status == "active").all()
        for sub in docs:
            if sub.ended_at:
                bitis = sub.ended_at.replace(tzinfo=timezone.utc) if sub.ended_at.tzinfo is None else sub.ended_at
                if bitis <= simdi:
                    sub.status = "expired"
        db.commit()
    finally:
        db.close()


def start_scheduler(app=None) -> None:
    """Scheduler'ı başlatır. Uygulama başlangıcında çağrılmalı."""

    scheduler.add_job(
        retention_job,
        CronTrigger(hour=2, minute=0),
        id="retention_job",
        replace_existing=True,
    )
    scheduler.add_job(
        membership_expiry_check,
        CronTrigger(hour=3, minute=0),
        id="membership_expiry_check",
        replace_existing=True,
    )
    scheduler.start()
