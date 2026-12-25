"""Zamanlanmış işler: bekletme, üyelik kontrolü, deneme hatırlatması, token temizliği, KVKK silme kuyruğu (F1 adım 6)."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import List

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from documents.retention import run_retention_job
from db.database import SessionLocal
from db.models import Subscription, RegistrationToken, User, Consent, ProfessionalDocument

scheduler = BackgroundScheduler()


def retention_job() -> None:
    """Her gece 02:00'de çalışır. Bekletme politikasına göre belgeleri siler."""
    silinen = run_retention_job()
    if silinen:
        print(f"[retention_job] {len(silinen)} belge silindi: {silinen}")


def membership_expiry_check() -> None:
    """Her gün 03:00'de çalışır. Süresi dolan abonelikleri 'expired' yapar."""
    db = SessionLocal()
    try:
        simdi = datetime.now(timezone.utc)
        subs = db.query(Subscription).filter(Subscription.status == "active").all()
        for sub in subs:
            if sub.ended_at:
                bitis = sub.ended_at.replace(tzinfo=timezone.utc) if sub.ended_at.tzinfo is None else sub.ended_at
                if bitis <= simdi:
                    sub.status = "expired"
        db.commit()
    finally:
        db.close()


def trial_expiry_reminder() -> None:
    """Her gün 09:00'de çalışır. Deneme bitişi 2 gün ve 1 gün kalan kullanıcılara hatırlatma gönderir."""
    db = SessionLocal()
    try:
        simdi = datetime.now(timezone.utc)
        # 2 gün ve 1 gün kala hatırlatma
        for gun_farki in (2, 1):
            hedef = simdi + timedelta(days=gun_farki)
            baslangic_gun = hedef.replace(hour=0, minute=0, second=0, microsecond=0)
            bitis_gun = baslangic_gun + timedelta(days=1)
            subs = (
                db.query(Subscription)
                .filter(Subscription.status == "trial")
                .filter(Subscription.ended_at >= baslangic_gun)
                .filter(Subscription.ended_at < bitis_gun)
                .all()
            )
            for sub in subs:
                user = db.query(User).filter(User.id == sub.user_id).first()
                if user and user.email:
                    # E-posta gönderimi EmailSender entegrasyonu ile yapılacak (F1 adım 5'te EmailSender soyutlaması var)
                    print(f"[trial_reminder] {user.email} - deneme bitişi {gun_farki} gün sonra")
    finally:
        db.close()


def token_cleanup() -> None:
    """Her gün 04:00'de çalışır. Süresi dolmuş kullanılmamış tokenları siler."""
    db = SessionLocal()
    try:
        simdi = datetime.now(timezone.utc)
        expired = (
            db.query(RegistrationToken)
            .filter(RegistrationToken.expires_at < simdi)
            .filter(RegistrationToken.used_at.is_(None))
            .all()
        )
        for token in expired:
            db.delete(token)
        db.commit()
        if expired:
            print(f"[token_cleanup] {len(expired)} süresi dolmuş token silindi")
    finally:
        db.close()


def kvkk_permanent_deletion_queue() -> None:
    """Her gece 05:00'de çalışır. Yumuşak silinmiş (revoked) KVKK kayıtlarının 30 gün geçmiş olanlarını kalıcı siler."""
    db = SessionLocal()
    try:
        simdi = datetime.now(timezone.utc)
        esik = simdi - timedelta(days=30)
        # Revoked consent kayıtlarının sahibi kullanıcıların verilerini kalıcı sil
        old_consents = (
            db.query(Consent)
            .filter(Consent.revoked_at.isnot(None))
            .filter(Consent.revoked_at < esik)
            .all()
        )
        # Not: Kalıcı silme işlemi GDPR/KVKK uyumlu olmalı; burada sadece işaretleyici log
        if old_consents:
            print(f"[kvkk_deletion] {len(old_consents)} eski consent kaydı bulundu, kalıcı silme kuyruğunda")
            # Gerçek silme işlemi burada yapılacak (kullanıcı verisi, belgeler, oturumlar)
            # Şimdilik sadece log; gerçek silme F4'te test edilecek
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
    scheduler.add_job(
        trial_expiry_reminder,
        CronTrigger(hour=9, minute=0),
        id="trial_expiry_reminder",
        replace_existing=True,
    )
    scheduler.add_job(
        token_cleanup,
        CronTrigger(hour=4, minute=0),
        id="token_cleanup",
        replace_existing=True,
    )
    scheduler.add_job(
        kvkk_permanent_deletion_queue,
        CronTrigger(hour=5, minute=0),
        id="kvkk_permanent_deletion_queue",
        replace_existing=True,
    )
    scheduler.start()
