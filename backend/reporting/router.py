"""Sunucu tarafı PDF + QR + /verify API uçları (F1 adım 12)."""

from __future__ import annotations

import io
import uuid
from datetime import datetime, timezone
from typing import Any, Dict

import qrcode
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from auth.dependencies import get_current_active_user
from db.database import get_db
from db.models import User, Report

router = APIRouter(prefix="/api/v1/report", tags=["report"])


def _generate_pdf(markdown_text: str, report_number: str) -> bytes:
    """Markdown metnini basit PDF'e dönüştürür."""
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, f"Saha Karar Raporu — {report_number}")
    y -= 30

    p.setFont("Helvetica", 10)
    for line in markdown_text.split("\n"):
        if y < 50:
            p.showPage()
            p.setFont("Helvetica", 10)
            y = height - 50
        p.drawString(50, y, line[:100])  # Satır kırpma
        y -= 14

    p.save()
    buffer.seek(0)
    return buffer.read()


def _generate_qr(verify_url: str) -> bytes:
    """QR kod üretir (PNG bytes)."""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(verify_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.read()


@router.post("/generate/{session_id}")
async def generate_report_pdf(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Oturum için PDF rapor üretir, QR kod ve doğrulama URL'si döndürür."""

    from engine.decision_engine import evaluate_session
    from engine.report_builder import build_markdown_report

    # Oturum verisini yükle (SQLite'tan)
    import json
    import sqlite3
    from pathlib import Path

    db_path = Path(__file__).resolve().parent.parent / "data" / "saha_karar.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT data_json FROM sessions WHERE id = ?", (session_id,)).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oturum bulunamadı.")

    session_data = json.loads(row["data_json"])
    evaluation = session_data.get("last_evaluation") or evaluate_session(session_data)
    report_md = build_markdown_report(session=session_data, evaluation=evaluation, report_level="L2")

    # Rapor numarası üret
    report_number = f"SK-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"

    # PDF üret
    pdf_bytes = _generate_pdf(report_md, report_number)

    # QR kod için doğrulama URL'si
    verify_url = f"https://api.92-6-72-58.sslip.io/api/v1/report/verify/{report_number}"
    qr_bytes = _generate_qr(verify_url)

    # Rapor kaydını DB'ye yaz
    report = Report(
        session_id=session_id,
        report_number=report_number,
        report_level="L2",
        report_markdown=report_md,
        version=1,
        created_at=datetime.now(timezone.utc),
    )
    db.add(report)
    db.commit()

    return {
        "report_number": report_number,
        "session_id": session_id,
        "verify_url": verify_url,
        "pdf_size_bytes": len(pdf_bytes),
        "qr_size_bytes": len(qr_bytes),
        "download_url": f"/api/v1/report/download/{report_number}",
    }


@router.get("/download/{report_number}")
async def download_report_pdf(
    report_number: str,
    db: Session = Depends(get_db),
) -> StreamingResponse:
    """PDF raporu indirir."""

    report = db.query(Report).filter(Report.report_number == report_number).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rapor bulunamadı.")

    pdf_bytes = _generate_pdf(report.report_markdown or "", report_number)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={report_number}.pdf"},
    )


@router.get("/verify/{report_number}", response_class=HTMLResponse)
async def verify_report(
    report_number: str,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Rapor doğrulama sayfası (QR ile erişim)."""

    report = db.query(Report).filter(Report.report_number == report_number).first()
    if not report:
        return HTMLResponse(
            content="<h1>Rapor bulunamadı</h1><p>Bu rapor numarası geçersiz veya silinmiş.</p>",
            status_code=404,
        )

    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html lang="tr">
        <head><meta charset="utf-8"><title>Rapor Doğrulama</title></head>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px;">
            <h1 style="color: #2d8a4e;">Rapor Doğrulandı</h1>
            <p><strong>Rapor Numarası:</strong> {report_number}</p>
            <p><strong>Oturum:</strong> {report.session_id}</p>
            <p><strong>Seviye:</strong> {report.report_level}</p>
            <p><strong>Oluşturulma:</strong> {report.created_at.isoformat() if report.created_at else '-'}</p>
            <hr>
            <p style="color: #666; font-size: 12px;">
                Bu doğrulama sayfası, rapor özgünlüğünü teyit etmek içindir.
                Rapor içeriği için veya orijinal PDF'i indirmek için yetkili erişim gereklidir.
            </p>
        </body>
        </html>
        """
    )
