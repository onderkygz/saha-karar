"""Oracle Ortak Çekirdek API (FastAPI + NVIDIA Vision + Deterministik Karar Motoru + OpenAPI)."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sqlite3
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Mevcut deterministik plugin motorunu doğrudan bağla (tek kaynak doğruluk)
PLUGIN_SERVER_DIR = BASE_DIR.parent / "engine"
if str(PLUGIN_SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(PLUGIN_SERVER_DIR))

from decision_engine import MANDATORY_DISCLAIMER, evaluate_session, validate_measurements  # noqa: E402
from directive_builder import PHOTO_TYPES, build_vision_directive  # noqa: E402
from geofence import verify_location_gate  # noqa: E402
from report_builder import build_markdown_report  # noqa: E402
from vision_schema import VISION_SCAN_CONTRACT, validate_vision_payload  # noqa: E402
from nvidia_vision import (  # noqa: E402
    analyze_photo_with_nvidia,
    get_nvidia_config,
    load_root_character,
    narrate_report_with_ai,
)

from auth.dependencies import require_role  # noqa: E402
from auth.middleware import RateLimitMiddleware, init_rate_limiting  # noqa: E402
from auth.router import router as auth_router  # noqa: E402
from db.base import SessionLocal  # noqa: E402
from db.database import get_db  # noqa: E402
from documents.router import router as documents_router  # noqa: E402
from documents.scheduler_jobs import start_scheduler  # noqa: E402
from geocoding.router import router as geocoding_router  # noqa: E402
from review.router import router as review_router  # noqa: E402
from reporting.router import router as reporting_router  # noqa: E402
from kvkk.router import router as kvkk_router  # noqa: E402
from training.router import router as training_router  # noqa: E402

GEOFENCE_MODE = os.getenv("GEOFENCE_MODE", "test_bypass").strip().lower()
SQLITE_PATH = Path(os.getenv("SQLITE_PATH", str(BASE_DIR / "data" / "saha_karar.db")))
SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            data_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def _save_session(session_id: str, data: Dict[str, Any]) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _db() as conn:
        conn.execute(
            """
            INSERT INTO sessions (id, created_at, updated_at, data_json)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET updated_at = excluded.updated_at, data_json = excluded.data_json
            """,
            (session_id, data.get("created_at", now), now, json.dumps(data, ensure_ascii=False)),
        )
        conn.commit()


def _load_session(session_id: str) -> Dict[str, Any]:
    with _db() as conn:
        row = conn.execute("SELECT data_json FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail=f"Oturum bulunamadı: {session_id}")
    return json.loads(row["data_json"])


_SESSION_LOCKS: Dict[str, threading.Lock] = {}
_SESSION_LOCKS_GUARD = threading.Lock()


def _session_lock(session_id: str) -> threading.Lock:
    with _SESSION_LOCKS_GUARD:
        return _SESSION_LOCKS.setdefault(session_id, threading.Lock())


def _mutate_session(session_id: str, update) -> Any:
    """Read-modify-write one session under a per-session lock and SQLite write transaction.

    Concurrent uploads and manual K1 submissions can otherwise load the same old
    document and overwrite each other. The lock serializes the mutation; the
    transaction makes the re-read and write atomic.
    """
    lock = _session_lock(session_id)
    with lock:
        conn = sqlite3.connect(SQLITE_PATH, timeout=15)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT data_json FROM sessions WHERE id = ?", (session_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail=f"Oturum bulunamadı: {session_id}")
            data = json.loads(row["data_json"])
            result = update(data)
            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                "UPDATE sessions SET updated_at = ?, data_json = ? WHERE id = ?",
                (now, json.dumps(data, ensure_ascii=False), session_id),
            )
            conn.commit()
            return result
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


class CreateSessionRequest(BaseModel):
    address: str = Field(..., min_length=3, description="İncelenen yapı/daire adresi")
    facility_class: str = Field(default="konut", description="konut | ticari | endustriyel")
    earthing_system: str = Field(default="TT", description="TT | TN | TN-S | TN-C-S | IT")
    installation_status: str = Field(default="mevcut_tesis", description="yeni_tesis | mevcut_tesis | gecici_santiye")
    supply_phase: str = Field(default="1F_230V", description="1F_230V | 3F_400V")
    single_meter_building: bool = False
    user_role: str = Field(default="alici", pattern="^(alici|emlakci|eksper)$", description="alici | emlakci | eksper")
    client_platform: str = Field(default="web", description="web | mobile | tablet | antigravity | chatgpt | gemini")


class LocationCheckRequest(BaseModel):
    declared_lat: Optional[float] = None
    declared_lon: Optional[float] = None
    gps_lat: Optional[float] = None
    gps_lon: Optional[float] = None
    gps_accuracy_m: Optional[float] = None


class VisionBase64Request(BaseModel):
    image_data_url: str = Field(..., description="data:image/jpeg;base64,... formatında fotoğraf")
    filename: str = Field(default="saha_foto.jpg")
    photo_type: str = Field(default="pano", description="pano | priz | sayac_kofre | banyo_islak_hacim | asma_tavan_buat | endustriyel_pano_kompanzasyon | genel")
    measurements: Optional[Dict[str, Any]] = None
    emergency_flags: Optional[Dict[str, Any]] = None


class ManualEvidenceRequest(BaseModel):
    vision: Optional[Dict[str, Any]] = None
    measurements: Optional[Dict[str, Any]] = None
    emergency_flags: Optional[Dict[str, Any]] = None
    out_of_scope_domain: Optional[str] = None


app = FastAPI(
    title="Saha Karar · Oracle Ortak Çekirdek API",
    version="4.1.0",
    description=(
        "Web (Masaüstü), Mobil (iOS/Android), Tablet, Antigravity, ChatGPT ve Gemini istemcileri için "
        "ortak deterministik elektrik tesisatı ekspertiz karar motoru ve NVIDIA Vision görsel tarama servisi."
    ),
)

# CORS: yalnız web uygulaması kökeni (F1 adım 7)
_ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8080").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Güvenlik başlıkları (F1 adım 7)
from security.headers import SecurityHeadersMiddleware  # noqa: E402
from security.output_guard import get_applicable_standards, validate_narrated_markdown  # noqa: E402
app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(RateLimitMiddleware)
init_rate_limiting(app)
app.include_router(auth_router, prefix="/api/v1/auth")
app.include_router(documents_router, prefix="/api/v1/documents")
app.include_router(geocoding_router)
app.include_router(review_router)
app.include_router(reporting_router)
app.include_router(kvkk_router)
app.include_router(training_router)


@app.on_event("startup")
def _startup_scheduler() -> None:
    """Uygulama başlangıcında APScheduler'ı başlatır (bekletme + üyelik kontrolü)."""
    start_scheduler(app)


@app.get("/health")
def health() -> Dict[str, Any]:
    nv = get_nvidia_config()
    return {
        "status": "ok",
        "service": "saha-karar-oracle-core",
        "version": "4.1.0",
        "deployment_profile": "oracle-cpu-dual-vision",
        "geofence_mode": GEOFENCE_MODE,
        "vision_chain": [
            {"provider": "nvidia_primary", "model": nv["model"], "configured": nv["primary_configured"]},
            {"provider": "nvidia_fallback", "model": nv["fallback_model"], "configured": nv["secondary_configured"]},
            {"provider": "gemini_fallback", "model": nv["gemini_model"], "configured": nv["gemini_configured"]},
        ],
        "ocr_enabled": nv["ocr_enabled"],
        "photo_types": PHOTO_TYPES,
    }


@app.post("/api/v1/sessions")
def create_session(req: CreateSessionRequest) -> Dict[str, Any]:
    session_id = "SES-" + uuid.uuid4().hex[:10].upper()
    now = datetime.now(timezone.utc).isoformat()
    geofence_result = verify_location_gate(
        session_id=session_id,
        declared_lat=None,
        declared_lon=None,
        device_lat=None,
        device_lon=None,
        mode=GEOFENCE_MODE,
    )
    default_level = "L3" if req.user_role == "eksper" else "L2"
    session = {
        "session_id": session_id,
        "created_at": now,
        "user_role": req.user_role,
        "default_report_level": default_level,
        "client_platform": req.client_platform,
        "context": {
            "address": req.address,
            "facility_class": req.facility_class,
            "earthing_system": req.earthing_system,
            "installation_status": req.installation_status,
            "supply_phase": req.supply_phase,
            "single_meter_building": req.single_meter_building,
        },
        "location_gate": geofence_result,
        "vision": {},
        "measurements": {},
        "emergency_flags": {},
        "evidence_history": [],
        "last_evaluation": None,
    }
    _save_session(session_id, session)
    return {
        "session_id": session_id,
        "user_role": req.user_role,
        "default_report_level": default_level,
        "geofence_mode": GEOFENCE_MODE,
        "location_gate": geofence_result,
        "vision_contract_version": VISION_SCAN_CONTRACT["contract_version"],
    }


@app.get("/api/v1/sessions")
def list_sessions(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> Dict[str, Any]:
    """SQLite oturum kayıtlarını en yeni önce özet liste olarak döner."""
    conn = _db()
    try:
        rows = conn.execute(
            "SELECT id, created_at, updated_at, data_json FROM sessions ORDER BY updated_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
        total = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
    finally:
        conn.close()

    items: List[Dict[str, Any]] = []
    for row in rows:
        try:
            data = json.loads(row["data_json"])
        except Exception:
            data = {}
        ctx = data.get("context") or {}
        last_eval = data.get("last_evaluation") or {}
        measurements = data.get("measurements") or {}
        items.append(
            {
                "session_id": row["id"],
                "address": ctx.get("address") or "",
                "facility_class": ctx.get("facility_class") or "konut",
                "user_role": data.get("user_role") or "alici",
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "decision_code": last_eval.get("decision_code"),
                "score": last_eval.get("score"),
                "has_k1": any(v is not None and v != "" for v in measurements.values()),
            }
        )
    return {"count": total, "sessions": items}


@app.get("/api/v1/admin/users")
def admin_list_users(
    limit: int = Query(default=100, ge=1, le=500),
    current_user=Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Yalnız admin: PII-minimal kullanıcı listesi."""
    from db.models import User as DbUser

    users = db.query(DbUser).order_by(DbUser.id.desc()).limit(limit).all()
    return {
        "count": len(users),
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "is_verified": u.is_verified,
                "created_at": u.created_at.isoformat() if u.created_at else None,
            }
            for u in users
        ],
    }


@app.get("/api/v1/admin/audit-log")
def admin_list_audit_log(
    limit: int = Query(default=100, ge=1, le=500),
    current_user=Depends(require_role(["admin"])),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Yalnız admin: son denetim kayıtları."""
    from db.models import AuditLog

    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(limit).all()
    return {
        "count": len(logs),
        "entries": [
            {
                "id": e.id,
                "user_id": e.user_id,
                "action": e.action,
                "target_table": e.target_table,
                "target_id": e.target_id,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in logs
        ],
    }


@app.get("/api/v1/sessions/{session_id}")
def get_session(session_id: str) -> Dict[str, Any]:
    return _load_session(session_id)


@app.post("/api/v1/sessions/{session_id}/location")
def check_location_gate(session_id: str, req: LocationCheckRequest) -> Dict[str, Any]:
    session = _load_session(session_id)
    res = verify_location_gate(
        session_id=session_id,
        declared_lat=req.declared_lat,
        declared_lon=req.declared_lon,
        device_lat=req.gps_lat,
        device_lon=req.gps_lon,
        mode=GEOFENCE_MODE,
    )
    session["location_gate"] = res
    _save_session(session_id, session)
    return {"session_id": session_id, "location_gate": res}


@app.get("/api/v1/character")
def get_root_character() -> Dict[str, Any]:
    """Web, Mobil, Tablet, Antigravity, ChatGPT ve Gemini için tek kaynak Kök Karakter anayasası."""
    return {
        "version": "1.0",
        "name": "Saha Karar Kök Karakteri",
        "system_prompt": load_root_character(),
    }


@app.get("/api/v1/directive")
def get_directive(
    facility_class: str = Query(default="konut"),
    photo_type: str = Query(default="pano"),
    earthing_system: str = Query(default="TT"),
) -> Dict[str, Any]:
    return build_vision_directive(
        facility_class=facility_class,
        photo_type=photo_type,
        earthing_system=earthing_system,
    )


def _ingest_vision_sample(image_bytes, photo_type, ctx, prediction, auth_header):
    from training.ingest import maybe_ingest_training_sample

    db = SessionLocal()
    try:
        maybe_ingest_training_sample(
            image_bytes, photo_type, ctx.get("facility_class", "konut"),
            ctx.get("earthing_system", "TT"), prediction, auth_header, db,
        )
    finally:
        db.close()


async def _run_vision_pipeline(
    session_id: str,
    image_bytes: bytes,
    mime_type: str,
    filename: str,
    photo_type: str,
    auth_header: Optional[str] = None,
    measurements: Optional[Dict[str, Any]] = None,
    emergency_flags: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    session = _load_session(session_id)
    gate = session.get("location_gate") or {}
    if not gate.get("allowed", False):
        raise HTTPException(
            status_code=403,
            detail={
                "code": gate.get("status", "LOCATION_MISMATCH"),
                "message": "Konum kapısı doğrulanmadan görsel tarama yapılamaz.",
            },
        )

    sha256_hex = hashlib.sha256(image_bytes).hexdigest()
    b64 = base64.b64encode(image_bytes).decode("ascii")
    data_url = f"data:{mime_type};base64,{b64}"

    ctx = session["context"]
    directive = build_vision_directive(
        facility_class=ctx.get("facility_class", "konut"),
        photo_type=photo_type,
        earthing_system=ctx.get("earthing_system", "TT"),
    )

    if measurements:
        measurement_errors = validate_measurements(
            measurements,
            ctx.get("earthing_system", "TT"),
        )
        if measurement_errors:
            raise HTTPException(
                status_code=422,
                detail={"code": "INVALID_MEASUREMENT", "errors": measurement_errors},
            )

    try:
        nv_out = await analyze_photo_with_nvidia(
            image_data_url=data_url,
            directive=directive,
            photo_sha256=sha256_hex,
            photo_filename=filename,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Görsel analiz başarısız: {exc}") from exc

    validated = validate_vision_payload(nv_out["vision_payload"])
    if not validated["valid"]:
        raise HTTPException(
            status_code=422,
            detail={"message": "NVIDIA Vision yanıtı K2 şemasına uymadı.", "errors": validated["errors"]},
        )

    def apply(data: Dict[str, Any]) -> Dict[str, Any]:
        data["vision"] = validated["normalized"]
        data["measurements"] = data.get("measurements") or {}
        data["emergency_flags"] = data.get("emergency_flags") or {}
        data.setdefault("evidence_history", [])
        if measurements:
            data["measurements"].update(measurements)
        if emergency_flags:
            data["emergency_flags"].update(emergency_flags)
        data["evidence_history"].insert(
            0,
            {
                "filename": filename,
                "photo_type": photo_type,
                "sha256": sha256_hex,
                "model": nv_out["model"],
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
        data["last_evaluation"] = evaluate_session(data)
        return data["last_evaluation"]

    evaluation = _mutate_session(session_id, apply)

    if auth_header:
        try:
            await run_in_threadpool(
                _ingest_vision_sample, image_bytes, photo_type, ctx,
                validated["normalized"], auth_header,
            )
        except Exception:
            # Oturum açma veya kapatma hataları da analiz yanıtını etkilememeli.
            pass

    return {
        "session_id": session_id,
        "photo_sha256": sha256_hex,
        "model": nv_out["model"],
        "location_stamp": gate.get("location_stamp", "TEST_MODE_LOCATION_UNVERIFIED"),
        "vision_k2": validated["normalized"],
        "evaluation": evaluation,
        "disclaimer": MANDATORY_DISCLAIMER,
    }


@app.post("/api/v1/sessions/{session_id}/vision/analyze")
async def analyze_vision_json(session_id: str, req: VisionBase64Request, request: Request) -> Dict[str, Any]:
    if "," not in req.image_data_url or not req.image_data_url.startswith("data:image/"):
        raise HTTPException(status_code=400, detail="image_data_url geçerli 'data:image/...;base64,...' formatında olmalıdır.")
    header, b64_part = req.image_data_url.split(",", 1)
    mime_type = header.split(";")[0].replace("data:", "").strip()
    try:
        raw_bytes = base64.b64decode(b64_part)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Base64 görsel verisi çözülemedi.") from exc

    return await _run_vision_pipeline(
        session_id=session_id,
        image_bytes=raw_bytes,
        mime_type=mime_type,
        filename=req.filename,
        auth_header=request.headers.get("authorization"),
        photo_type=req.photo_type,
        measurements=req.measurements,
        emergency_flags=req.emergency_flags,
    )


@app.post("/api/v1/sessions/{session_id}/vision/upload")
async def analyze_vision_multipart(
    session_id: str,
    request: Request,
    file: UploadFile = File(...),
    photo_type: str = Form(default="pano"),
) -> Dict[str, Any]:
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Boş dosya yüklendi.")
    mime_type = file.content_type or "image/jpeg"
    return await _run_vision_pipeline(
        session_id=session_id,
        image_bytes=raw_bytes,
        mime_type=mime_type,
        filename=file.filename or "saha_foto.jpg",
        auth_header=request.headers.get("authorization"),
        photo_type=photo_type,
    )


@app.post("/api/v1/sessions/{session_id}/evidence")
def submit_external_ai_evidence(session_id: str, req: ManualEvidenceRequest) -> Dict[str, Any]:
    """ChatGPT, Gemini veya Antigravity kullanıcılarının kendi vision modelleriyle çıkardığı K2 + K1 verisini değerlendirir."""
    session = _load_session(session_id)
    validated_vision = None
    if req.vision:
        validated_vision = validate_vision_payload(req.vision)
        if not validated_vision["valid"]:
            raise HTTPException(status_code=422, detail=validated_vision["errors"])

    if req.measurements:
        measurement_errors = validate_measurements(
            req.measurements,
            session["context"].get("earthing_system", "TT"),
        )
        if measurement_errors:
            raise HTTPException(
                status_code=422,
                detail={"code": "INVALID_MEASUREMENT", "errors": measurement_errors},
            )

    def apply(data: Dict[str, Any]) -> Dict[str, Any]:
        if validated_vision:
            data["vision"] = validated_vision["normalized"]
        data["measurements"] = data.get("measurements") or {}
        data["emergency_flags"] = data.get("emergency_flags") or {}
        if req.measurements:
            data["measurements"].update(req.measurements)
        if req.emergency_flags:
            data["emergency_flags"].update(req.emergency_flags)
        if req.out_of_scope_domain:
            data["out_of_scope_domain"] = req.out_of_scope_domain
        data["last_evaluation"] = evaluate_session(data)
        return data["last_evaluation"]

    evaluation = _mutate_session(session_id, apply)
    return {
        "session_id": session_id,
        "location_stamp": (session.get("location_gate") or {}).get("location_stamp", "TEST_MODE_LOCATION_UNVERIFIED"),
        "evaluation": evaluation,
        "disclaimer": MANDATORY_DISCLAIMER,
    }


@app.get("/api/v1/sessions/{session_id}/report")
async def get_session_report(
    session_id: str,
    level: Optional[str] = Query(default=None, pattern="^(L2|L3)$", description="Boş bırakılırsa üye rolüne göre otomatik seçilir (eksper=L3, diğerleri=L2)"),
    lang: Optional[str] = Query(default=None, pattern="^(alici|eksper|emlakci)$", description="Hedef okuyucu dili; boş bırakılırsa oturumdaki user_role kullanılır"),
    narrate: bool = Query(default=False, description="True ise Kök Karakter Mod B ile seçilen dilde AI anlatımı üretir"),
) -> Dict[str, Any]:
    session = _load_session(session_id)
    session_role = session.get("user_role", "alici")
    resolved_lang = lang or session_role
    resolved_level = level or session.get("default_report_level") or ("L3" if session_role == "eksper" else "L2")
    evaluation = session.get("last_evaluation") or evaluate_session(session)
    report_md = build_markdown_report(session=session, evaluation=evaluation, report_level=resolved_level)
    stamp = (session.get("location_gate") or {}).get("location_stamp", "TEST_MODE_LOCATION_UNVERIFIED")

    narrated_md = None
    narration_model = None
    guard_triggered = False
    guard_violations: List[str] = []
    facility_class = (session.get("context") or {}).get("facility_class", "konut")
    applicable_standards = get_applicable_standards(facility_class)
    if narrate:
        try:
            nar = await narrate_report_with_ai(
                evaluation=evaluation,
                report_markdown=report_md,
                lang=resolved_lang,
                level=resolved_level,
                location_stamp=stamp,
            )
            guarded = validate_narrated_markdown(
                narrated_md=nar["markdown"],
                evaluation=evaluation,
                fallback_markdown=report_md,
                location_stamp=stamp,
                mandatory_disclaimer=MANDATORY_DISCLAIMER,
            )
            narrated_md = guarded["markdown"]
            guard_triggered = guarded["guard_triggered"]
            guard_violations = guarded["violations"]
            narration_model = nar["model"]
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Mod B anlatım üretilemedi: {exc}") from exc

    return {
        "session_id": session_id,
        "session_user_role": session_role,
        "target_lang": resolved_lang,
        "level": resolved_level,
        "location_stamp": stamp,
        "evaluation": evaluation,
        "applicable_standards": applicable_standards,
        "report_markdown": report_md,
        "narrated_markdown": narrated_md,
        "narration_model": narration_model,
        "guard_triggered": guard_triggered,
        "guard_violations": guard_violations,
        "disclaimer": MANDATORY_DISCLAIMER,
    }


WEB_APP_DIR = BASE_DIR.parent / "web"
if WEB_APP_DIR.is_dir():
    app.mount("/studio", StaticFiles(directory=str(WEB_APP_DIR), html=True), name="studio")
