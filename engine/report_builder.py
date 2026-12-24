"""L2 Technical Decision Summary and L3 7-Section Bilirkisi Preliminary Report Builder."""

from __future__ import annotations

from typing import Any, Dict, List


def build_markdown_report(
    session: Dict[str, Any],
    evaluation: Dict[str, Any],
    report_level: str = "L2",
) -> str:
    """Render deterministic evaluation into L2 (Summary) or L3 (7-Section Bilirkisi) Markdown."""
    level = str(report_level or "L2").strip().upper()
    ctx = session.get("context", {})
    addr = ctx.get("declared_address") or "Belirtilmedi"
    loc_stamp = evaluation.get("location_stamp", "UNKNOWN")
    decision = evaluation.get("decision_code", "KARAR-4")
    status = evaluation.get("status_label", "VERİ YETERSİZ")
    score = evaluation.get("score")
    score_str = f"{score} / 100" if score is not None else "Askıda"

    lines: List[str] = []

    if decision == "KARAR-5":
        lines.append("# ACİL CAN GÜVENLİĞİ UYARISI (KARAR-5)")
        lines.append("")
        lines.append(f"**ACİL EYLEM:** {evaluation.get('immediate_action')}")
        lines.append("")
        lines.append("**Tespit Edilen Aktif Tehlikeler:**")
        for h in evaluation.get("active_hazards", []):
            lines.append(f"- {h}")
        lines.append("")
        lines.append(f"> {evaluation.get('disclaimer')}")
        return "\n".join(lines)

    if decision == "KARAR-6":
        lines.append("# KAPSAM DIŞI / YETKİLİ MERCİ SEVKİ (KARAR-6)")
        lines.append("")
        lines.append(f"- **Adres:** {addr}")
        lines.append(f"- **Sevk Gerekçesi:** {evaluation.get('referral_reason')}")
        lines.append("")
        lines.append(f"> {evaluation.get('disclaimer')}")
        return "\n".join(lines)

    findings = evaluation.get("findings", [])
    cat_a = [f for f in findings if f["category"] == "A"]
    cat_b = [f for f in findings if f["category"] == "B"]
    cat_c = [f for f in findings if f["category"] == "C"]

    if level == "L3":
        lines.append("# KONUT ELEKTRİK TESİSATI TEKNİK EKSPERTİZ VE BİLİRKİŞİ ÖN MÜTALAASI (L3)")
        lines.append("")
        lines.append(f"> **Konum Doğrulama Damgası:** `{loc_stamp}`")
        lines.append(f"> **Yetki Sınırı:** {evaluation.get('disclaimer')}")
        lines.append("")
        lines.append("## 1. Künye, Bağlam ve Kapsam")
        lines.append(f"- **Taşınmaz Adresi:** {addr}")
        lines.append(f"- **Şebeke Topolojisi:** {evaluation.get('context_resolved', {}).get('earthing_system')}")
        lines.append(f"- **Tesis Statüsü:** {evaluation.get('context_resolved', {}).get('installation_status')}")
        lines.append(f"- **Besleme Fazı:** {evaluation.get('context_resolved', {}).get('supply_phase')}")
        photo_hash = (session.get("vision") or {}).get("photo_sha256")
        lines.append(f"- **Görsel Kanıt SHA-256:** `{photo_hash or 'Yok / Yüklenmedi'}`")
        lines.append("")
        lines.append("## 2. Dayanak Mevzuat ve Standartlar")
        lines.append("- Elektrik İç Tesisleri Yönetmeliği (Madde 18 dahil)")
        lines.append("- Elektrik Tesislerinde Topraklamalar Yönetmeliği")
        lines.append("- TS HD 60364-4-41, TS HD 60364-6 (500V DC Meger), TS HD 60364-7-701 (Banyo Zon 0/1/2)")
        lines.append("- TS EN 61008-1 (30 mA / 300 mA RCD açma süreleri ve A Tipi seçimi)")
        lines.append("- TS HD 308 S2 (İletken renk kodları) ve EV şarj tesisatında TS 13912")
        lines.append("")
        lines.append("## 3. Bulgular ve Standart Karşılaştırma Matrisi")
        if findings:
            lines.append("| Sınıf | Kanıt | Bulgu | Dayanak | Nitelik |")
            lines.append("| :--- | :--- | :--- | :--- | :--- |")
            for f in findings:
                lines.append(
                    f"| Kat {f['category']} | {f['evidence_tier']} | {f['title']} | {f['standard']} | {f['legal_vs_practice']} |"
                )
        else:
            lines.append("- Girilen kanıtlar üzerinden aykırı bulgu tespit edilmedi.")
        lines.append("")
        lines.append("## 4. Risk Puanlaması ve Bağımsız Karar Hükmü")
        lines.append(f"- **GENEL RİSK SKORU:** `{score_str}`")
        lines.append(f"- **KARAR:** `{decision}` ({status})")
        lines.append(f"- **Hesaplama:** {evaluation.get('score_formula')}")
        lines.append(f"- **K1 Kanıt Paketi:** {'Tamam' if evaluation.get('k1_complete') else 'Eksik'}")
        if not evaluation.get('k1_complete'):
            lines.append(f"- **Eksik K1 Alanları:** {', '.join(evaluation.get('missing_k1_fields') or [])}")
        lines.append("")
        lines.append("## 5. Negatif Kural Uyarıları ve Fotoğraftan Görülemeyen Kör Noktalar")
        for w in evaluation.get("negative_rule_warnings", []):
            lines.append(f"- {w}")
        for b in evaluation.get("blind_spots", []):
            lines.append(f"- Kör nokta: {b}")
        if not evaluation.get("negative_rule_warnings") and not evaluation.get("blind_spots"):
            lines.append("- Ek uyarı bulunmamaktadır.")
        lines.append("")
        lines.append("## 6. Teknik Rehabilitasyon Kapsamı")
        if cat_a:
            lines.append("- **Kırım Gerektiren Kalemler (Kat A):** Duvar/şap kırım, yeniden borulama, ayrı linye ve topraklama/sıfırlama giderimi zorunludur.")
        if cat_b or cat_c:
            lines.append("- **Kırım Gerektirmeyen Kalemler (Kat B/C):** Pano revizyonu (A Tipi 30 mA RCD, B10/B16 şalt), 300 mA selektif RCD, kolon yenileme ve IP44/etiketleme işlemleri yapılmalıdır.")
        if not findings:
            lines.append("- Mevcut verilerle zorunlu kırım kalemi görünmemektedir; K1 cihaz ölçümleri tamamlanmalıdır.")
        lines.append("")
        lines.append("## 7. Sonuç ve Satın Alma / İşlem Öncesi Son Adım")
        lines.append(
            "- İmza, ödeme veya resmi süreç öncesi yetkili elektrik mühendisi/elektrikçi ile "
            "kalibrasyonlu cihazla topraklama (Ohm / Zs), Meger (500V DC) ve 30 mA RCD açma süresi testi yaptırılmalıdır."
        )
        return "\n".join(lines)

    # Default L2 concise expert decision format
    lines.append(f"## 1. GENEL RİSK SKORU VE BAĞIMSIZ KARAR")
    lines.append(f"- **Skor:** `{score_str}` | **Karar:** `{decision}` (**{status}**)")
    lines.append(f"- **Hesaplama:** {evaluation.get('score_formula')}")
    lines.append(f"- **K1 Kanıt Paketi:** {'Tamam' if evaluation.get('k1_complete') else 'Eksik'}")
    if not evaluation.get('k1_complete'):
        lines.append(f"- **Eksik K1 Alanları:** {', '.join(evaluation.get('missing_k1_fields') or [])}")
    lines.append(f"- **Konum Doğrulama:** `{loc_stamp}` | **Adres:** {addr}")
    lines.append("")
    lines.append("## 2. TESPİT EDİLEN KUSURLAR VE KANIT SEVİYESİ")
    for label, group in [("Kategori A (Kritik)", cat_a), ("Kategori B (Orta / Maliyetli)", cat_b), ("Kategori C (Hafif)", cat_c)]:
        lines.append(f"### {label}")
        if group:
            for f in group:
                lines.append(f"- **[{f['evidence_tier']}] {f['title']}** ({f['standard']}): {f['detail']}")
        else:
            lines.append("- Bulgu yok")
    if evaluation.get("negative_rule_warnings"):
        lines.append("### Kritik Uyarılar")
        for w in evaluation["negative_rule_warnings"]:
            lines.append(f"- {w}")
    lines.append("")
    lines.append("## 3. TAHMİNİ REVİZYON KAPSAMI VE KÖR NOKTALAR")
    if cat_a:
        lines.append("- **İşlem Türü:** Kırım gerektiren komple veya bölgesel tesisat yenilemesi (yüksek maliyet).")
    elif cat_b:
        lines.append("- **İşlem Türü:** Kırım gerektirmeyen pano/kolon/şalt revizyonu (pazarlık kalemi).")
    else:
        lines.append("- **İşlem Türü:** Yalnız basit şalt/mekanik düzenleme veya K1 ölçüm teyidi.")
    for b in evaluation.get("blind_spots", []):
        lines.append(f"- Doğrulanamayan kör nokta: {b}")
    lines.append("")
    lines.append("## 4. SATIN ALMA ÖNCESİ SON ADIM")
    lines.append(
        "- Karar öncesi kalibrasyonlu cihazla 30 mA RCD açma süresi (<300ms/<40ms), topraklama direnci (TN ise Zs) "
        "ve 500V DC Meger (>=1 MΩ) ölçümü yaptırın."
    )
    lines.append("")
    lines.append(f"> {evaluation.get('disclaimer')}")
    return "\n".join(lines)
