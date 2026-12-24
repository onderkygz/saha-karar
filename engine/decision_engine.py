"""Deterministic v3.1 Turkish Residential Electrical Expert Decision Engine."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

OUT_OF_SCOPE_DOMAINS = {
    "canli_calisma": "Enerjili (canlı) müdahale talimatı kapsam dışıdır; yetkili elektrikçi çağırın.",
    "yuksek_gerilim": "Yüksek/Orta gerilim ve trafo tesisleri EMO YG İşletme Sorumlusu kapsamındadır.",
    "atex": "Patlayıcı ortamlar (ATEX / Ex-Proof) sertifikalı uzman mühendis kapsamındadır.",
    "medikal_mahal": "TS HD 60364-7-710 medikal mahaller özel sağlık tesisi uzmanı kapsamındadır.",
    "pv_tasarim": "PV güneş enerjisi proje onayı SMM Elektrik Mühendisi kapsamındadır.",
    "urun_sertifikasyonu": "Ürün TSE/CE sertifikasyonu akredite laboratuvar kapsamındadır.",
}

MANDATORY_DISCLAIMER = (
    "Bu çıktı Türkiye elektrik mevzuatı ve standartlarına göre hazırlanmış belgesel/teknik "
    "uzman görüşüdür; resmi mahkeme bilirkişi raporu, uygunluk sertifikası, tasarım onayı, "
    "hukuki/sigorta görüşü veya canlı çalışma yetkisi yerine geçmez."
)


def validate_measurements(meas: Optional[Dict[str, Any]], earthing: str = "TT") -> List[str]:
    """Return human-readable validation errors for K1 measurements.

    Numeric evidence must be finite and physically plausible. Missing fields are
    handled by K1 completeness, not by this function: a missing value is not the
    same as a malformed value.
    """
    if meas is None:
        return []
    if not isinstance(meas, dict):
        return ["measurements bir JSON nesnesi olmalıdır."]

    errors: List[str] = []
    numeric_specs = {
        "earth_resistance_ohm": ("Topraklama direnci", False),
        "meger_insulation_mohm": ("Meger izolasyon direnci", True),
        "loop_impedance_zs_ohm": ("Hata çevrim empedansı", False),
    }
    for field, (label, require_positive) in numeric_specs.items():
        if field not in meas or meas[field] is None:
            continue
        value = meas[field]
        if isinstance(value, bool):
            errors.append(f"{label} sayısal değer olmalıdır.")
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            errors.append(f"{label} sayı olmalıdır.")
            continue
        if not math.isfinite(number):
            errors.append(f"{label} sonlu sayı olmalıdır.")
        elif number < 0 or (require_positive and number == 0):
            errors.append(f"{label} {'pozitif' if require_positive else 'negatif olmayan'} olmalıdır.")

    rcd = meas.get("rcd_test_result")
    if rcd is not None:
        rcd_text = str(rcd).strip().lower()
        if rcd_text not in {"pass", "fail", "button_only"}:
            errors.append("rcd_test_result pass | fail | button_only olmalıdır.")

    if "imd_verified" in meas and not isinstance(meas["imd_verified"], bool):
        errors.append("imd_verified true | false olmalıdır.")

    return errors


def _k1_completeness(meas: Optional[Dict[str, Any]], earthing: str) -> tuple[bool, List[str]]:
    """Return whether the supplied K1 measurements form a complete evidence bundle.

    A single earth resistance or a single insulation value is not a complete K1 set.
    TN requires Zs; IT requires insulation monitoring verification; TT requires the
    base bundle (earth resistance, insulation, RCD trip test).
    """
    missing: List[str] = []
    data = meas or {}
    if data.get("earth_resistance_ohm") is None:
        missing.append("earth_resistance_ohm")
    if data.get("meger_insulation_mohm") is None:
        missing.append("meger_insulation_mohm")
    rcd = str(data.get("rcd_test_result", "")).lower()
    if rcd not in {"pass", "fail"}:
        missing.append("rcd_test_result")
    if earthing in {"TN", "TN-S", "TN-C-S"} and data.get("loop_impedance_zs_ohm") is None:
        missing.append("loop_impedance_zs_ohm")
    if earthing == "IT" and not data.get("imd_verified"):
        missing.append("imd_verified")
    return (len(missing) == 0), missing


def _add_finding(
    findings: List[Dict[str, Any]],
    category: str,
    code: str,
    title: str,
    evidence_tier: str,
    standard: str,
    detail: str,
    legal_vs_practice: str = "standart_ve_mevzuat",
) -> None:
    findings.append(
        {
            "category": category,
            "code": code,
            "title": title,
            "evidence_tier": evidence_tier,
            "standard": standard,
            "detail": detail,
            "legal_vs_practice": legal_vs_practice,
        }
    )


def evaluate_session(session: Dict[str, Any]) -> Dict[str, Any]:
    """Run deterministic v3.1 expert evaluation on a session dictionary."""
    context = session.get("context", {})
    vision = session.get("vision") or {}
    meas = session.get("measurements") or {}
    emergency = session.get("emergency_flags") or {}
    out_of_scope_req = session.get("out_of_scope_domain")

    earthing = str(context.get("earthing_system", "TT")).upper()
    facility_class = str(context.get("facility_class", "konut")).lower()
    install_status = str(context.get("installation_status", "yeni_tesis")).lower()
    supply_phase = str(context.get("supply_phase", "1F_230V")).upper()
    single_meter = bool(context.get("single_meter_building", False))
    high_power_kw = context.get("high_power_appliance_kw")

    # 1. KARAR-5: Immediate Life Safety Gate (highest priority)
    active_hazards: List[str] = []
    if emergency.get("active_shock_or_tingling"):
        active_hazards.append("Aktif elektrik çarpması / duşta veya cihaz gövdesinde karıncalanma")
    if emergency.get("burning_smell_or_sparks"):
        active_hazards.append("Yanık kokusu, ark veya kıvılcım")
    if emergency.get("exposed_live_230v_in_wet_area"):
        active_hazards.append("Islak hacimde açıkta 230V canlı iletken")

    if active_hazards:
        return {
            "decision_code": "KARAR-5",
            "status_label": "ACİL CAN GÜVENLİĞİ MÜDAHALESİ",
            "score": 0,
            "score_formula": "ACİL VETO (KARAR-5): Puanlama durduruldu.",
            "location_stamp": session.get("location_stamp", "UNKNOWN"),
            "active_hazards": active_hazards,
            "immediate_action": (
                "TÜM İNCELEMEYİ DURDURUN. İlgili devrenin sigortasını veya daire ana şalterini "
                "derhal kapatın, ıslak yüzeye temas etmeyin ve yetkili elektrikçi çağırın."
            ),
            "findings": [],
            "negative_rule_warnings": [],
            "blind_spots": [],
            "disclaimer": MANDATORY_DISCLAIMER,
        }

    # 2. KARAR-6: Out-of-Scope Referral Gate
    if out_of_scope_req and str(out_of_scope_req).lower() in OUT_OF_SCOPE_DOMAINS:
        key = str(out_of_scope_req).lower()
        return {
            "decision_code": "KARAR-6",
            "status_label": "KAPSAM DIŞI / SEVK",
            "score": None,
            "score_formula": "KAPSAM DIŞI SEVK (KARAR-6)",
            "location_stamp": session.get("location_stamp", "UNKNOWN"),
            "referral_reason": OUT_OF_SCOPE_DOMAINS[key],
            "findings": [],
            "negative_rule_warnings": [],
            "blind_spots": [],
            "disclaimer": MANDATORY_DISCLAIMER,
        }

    measurement_errors = validate_measurements(meas, earthing)
    if measurement_errors:
        return {
            "decision_code": "KARAR-4",
            "status_label": "VERİ YETERSİZ (GEÇERSİZ ÖLÇÜM)",
            "score": None,
            "score_formula": "GEÇERSİZ ÖLÇÜM: puanlama askıda.",
            "location_stamp": session.get("location_stamp", "UNKNOWN"),
            "k1_complete": False,
            "missing_k1_fields": measurement_errors,
            "invalid_measurements": measurement_errors,
            "findings": [],
            "negative_rule_warnings": [],
            "blind_spots": [],
            "disclaimer": MANDATORY_DISCLAIMER,
        }

    findings: List[Dict[str, Any]] = []
    neg_warnings: List[str] = []
    blind_spots: List[str] = list(vision.get("blind_spots", []))

    has_k1 = bool(meas)
    has_k2 = bool(vision)
    only_k4 = (not has_k1) and (not has_k2)
    k1_complete, missing_k1 = _k1_completeness(meas, earthing)

    # --- Evaluate Visual Findings (K2) ---
    if has_k2:
        rcd_type = vision.get("rcd_30ma_type", "unreadable")
        if rcd_type == "missing":
            if earthing == "TT":
                _add_finding(
                    findings,
                    "A",
                    "TT_NO_30MA_RCD",
                    "TT sistemde 30 mA hayat koruma kaçak akım rölesi yok",
                    "K2",
                    "EİT md. 18 + Topraklamalar Yönetmeliği",
                    "TT şebekede 30 mA RCD olmadan dokunma gerilimi koruması kurulamaz.",
                )
            else:
                _add_finding(
                    findings,
                    "B",
                    "NO_30MA_RCD",
                    "Daire panosunda 30 mA RCD yok",
                    "K2",
                    "EİT md. 18 + TS HD 60364-4-41",
                    "Priz ve ıslak hacim devreleri 30 mA RCD ile korunmalıdır.",
                )
        elif rcd_type == "type_ac":
            inverter_evidence = str(vision.get("inverter_or_pulsed_load_evidence", "unreadable")).lower()
            if inverter_evidence == "yes":
                _add_finding(
                    findings,
                    "B",
                    "RCD_TYPE_AC_INVERTER_RISK",
                    "30 mA RCD AC Tipi (İnverter cihazlarda körleşme riski)",
                    "K2",
                    "TS EN 61008-1 + TS HD 60364",
                    "Modern inverter çamaşır/bulaşık makinesi ve indüksiyon ocaklar için A Tipi 30 mA RCD gerekir.",
                )
            else:
                _add_finding(
                    findings,
                    "C",
                    "RCD_TYPE_AC_LOAD_UNVERIFIED",
                    "30 mA RCD AC Tipi — yük tipi doğrulanmadı",
                    "K2",
                    "TS EN 61008-1 + TS HD 60364",
                    "AC Tipi RCD genel yüklerde yaygındır; inverter/pulsatil/elektronik yük varsa A Tipi gerekir. Yük listesi veya inverter kanıtı teyit edilmeli.",
                )
                neg_warnings.append(
                    "NEGATİF KURAL: AC Tipi 30 mA RCD için inverter/pulsatil/elektronik yük kanıtı yok; yük tipi teyidi gerekir."
                )

        if vision.get("zeroing_bridge_visible") == "yes":
            _add_finding(
                findings,
                "A",
                "ZEROING_BRIDGE",
                "Sıfırlama (Nötr-Toprak köprülemesi) tespit edildi",
                "K2",
                "Topraklamalar Yönetmeliği",
                "Nötr koparsa cihaz gövdelerine 230V faz gelir (ölümcül risk).",
            )

        if vision.get("earth_bar_populated") == "no":
            _add_finding(
                findings,
                "A",
                "EMPTY_EARTH_BAR",
                "Topraklama barası boş / temel topraklama bağlantısı görünmüyor",
                "K2",
                "Topraklamalar Yönetmeliği",
                "Koruma iletkeni (PE) bağlantısı yok; cihaz gövdeleri korumasız.",
            )

        if vision.get("bathroom_socket_within_60cm_zone") == "yes":
            _add_finding(
                findings,
                "A",
                "BATHROOM_ZONE_0_1_2_SOCKET",
                "Banyo Zon 0/1/2 (60 cm içi) standart 230V priz var",
                "K2",
                "TS HD 60364-7-701",
                "Küvet/duş sınırından 60 cm içinde IP44 kapaklı olsa dahi 230V priz yasaktır.",
            )

        fuses = vision.get("active_fuse_count")
        neutrals = vision.get("neutral_bar_blue_wire_count")
        if isinstance(fuses, int) and isinstance(neutrals, int) and fuses > 0 and (fuses - neutrals) >= 2:
            _add_finding(
                findings,
                "A",
                "SHARED_NEUTRAL_SUSPECTED",
                f"Ortak nötr bulgusu ({fuses} aktif sigortaya karşılık {neutrals} nötr kablosu)",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği",
                "Farklı linyelerin nötrleri birleştirilmiş; RCD sağlıklı tutmaz ve arıza izole edilemez.",
            )

        if vision.get("color_code_violation_ts_hd_308") == "yes":
            _add_finding(
                findings,
                "B",
                "COLOR_CODE_VIOLATION",
                "Kablo renk kodu ihlali (TS HD 308 S2 dışı renk kullanımı)",
                "K2",
                "TS HD 308 S2 / IEC 60446",
                "Faz Kahverengi/Siyah/Gri, Nötr Mavi, Toprak Sarı-Yeşil olmalıdır.",
            )

        if vision.get("yellow_green_used_as_live_bridge") == "yes":
            _add_finding(
                findings,
                "A",
                "PE_WIRE_USED_AS_LIVE_BRIDGE",
                "Sarı-yeşil (PE) kablo faz/köprü iletkeni olarak kullanılmış",
                "K2",
                "TS HD 308 S2 + IEC 60446 (Kesin Yasak)",
                "Koruma rengi (sarı-yeşil) enerjili hatta kesinlikle kullanılamaz; ölümcül çarpılma tuzağı oluşturur.",
            )

        if vision.get("bare_twisted_copper_busbar") == "yes":
            _add_finding(
                findings,
                "A",
                "BARE_TWISTED_COPPER_BUSBAR",
                "Barasız açıkta çıplak bakır burgu nötr/toprak bağlantısı",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği + TS HD 60364",
                "İzoleli klemens barası olmadan çıplak bakır burgu ark, oksitlenme ve kopma riski taşır.",
            )

        if vision.get("low_voltage_in_power_panel") == "yes":
            _add_finding(
                findings,
                "B",
                "LOW_VOLTAGE_IN_POWER_PANEL",
                "Kuvvetli akım (230V) panosu içinde zayıf akım (TV splitter/CAT6/modem adaptörü)",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği (Kuvvetli/Zayıf Akım Ayrımı)",
                "230V enerji hatları ile TV/CAT6/fiber donanımları ayrı bölmelerde veya ayrı panolarda olmalıdır.",
            )

        if vision.get("socket_wrong_phase_to_earth_terminal") == "yes":
            _add_finding(
                findings,
                "A",
                "SOCKET_PHASE_TO_EARTH_TERMINAL",
                "Priz toprak (E/PE) klemensine faz/kırmızı kablo bağlanmış",
                "K2",
                "TS 40 / IEC 60884-1 + Topraklamalar Yönetmeliği",
                "Toprak klemensine enerjili iletken bağlanması cihaz gövdelerine 230V gelmesine yol açar (ölümcül).",
            )

        if vision.get("socket_missing_blue_neutral_wire") == "yes":
            _add_finding(
                findings,
                "B",
                "SOCKET_MISSING_BLUE_NEUTRAL",
                "Priz bağlantısında mavi nötr kablosu yok (iki siyah/standart dışı renk)",
                "K2",
                "TS HD 308 S2 + TS 40",
                "Faz-nötr ayrımı görsel olarak yapılamaz; kalibrasyonlu ölçüm ve renk işaretlemesi gerekir.",
            )

        if vision.get("socket_exposed_bare_copper") == "yes":
            _add_finding(
                findings,
                "B",
                "SOCKET_EXPOSED_BARE_COPPER",
                "Priz klemensi dışında aşırı soyulmuş çıplak bakır iletken görünüyor",
                "K2",
                "TS 40 / IEC 60884-1",
                "İzolasyon klemens ağzına kadar gelmelidir; açıkta bakır kısa devre ve ark riski yaratır.",
            )

        if vision.get("socket_missing_plastic_box") == "yes":
            _add_finding(
                findings,
                "B",
                "SOCKET_MISSING_PLASTIC_BOX",
                "Priz sıva altı plastik kasa olmadan doğrudan kırık harç/tuğla içine monte edilmiş",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği",
                "Alev yaymayan sıva altı buat/kasa olmadan mekanik sabitleme ve yalıtım sağlanamaz.",
            )

        if vision.get("socket_near_gas_pipe") == "yes":
            _add_finding(
                findings,
                "B",
                "SOCKET_NEAR_GAS_PIPE",
                "Açık/gevşek priz bağlantısı doğalgaz fleks hortumu/tesisatı bitişiğinde",
                "K2",
                "İç Tesisat ve Gaz Güvenliği Mesafe Kuralları",
                "Elektrik ark/kıvılcım kaynağı ile gaz tesisatı arasında güvenli yalıtım ve mesafe sağlanmalıdır.",
            )

        if vision.get("missing_b10_lighting_breakers") == "yes":
            _add_finding(
                findings,
                "C",
                "MISSING_B10_LIGHTING_BREAKERS",
                "Panoda hiç B10 (10A) aydınlatma sigortası yok (tüm sigortalar B16/B20)",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği",
                "1.5 mm² aydınlatma sortileri 16A/20A sigorta altında aşırı ısınma riski taşır; aydınlatma linyeleri B10 olmalıdır.",
            )

        if vision.get("industrial_door_earth_strap_missing") == "yes":
            _add_finding(
                findings,
                "B",
                "INDUSTRIAL_DOOR_EARTH_STRAP_MISSING",
                "Metal pano kapağı-gövde arası esnek topraklama köprüsü eksik",
                "K2",
                "TS EN 61439-1 + Topraklamalar Yönetmeliği",
                "Metal pano kapakları üzerinde cihaz/lamba varsa gövdeye esnek koruma iletkeniyle bağlanmalıdır.",
            )

        if vision.get("spd_fault_red_indicator") == "yes":
            _add_finding(
                findings,
                "B",
                "SPD_FAULT_RED_INDICATOR",
                "Parafudr (SPD) kartuşu arızalı / kırmızı uyarı penceresi aktif",
                "K2",
                "TS EN 61643-11",
                "Aşırı gerilim koruması devre dışı kalmış; parafudr kartuşu derhal değiştirilmelidir.",
            )

        if vision.get("capacitor_swollen_or_leaking") == "yes":
            _add_finding(
                findings,
                "A",
                "CAPACITOR_SWOLLEN_OR_LEAKING",
                "Kompanzasyon kondansatöründe şişme, sızıntı veya yanık hasarı",
                "K2",
                "TS EN 61439 + İş Ekipmanları Yönetmeliği",
                "Patlama ve pano yangını riski; kondansatör grubu derhal devre dışı bırakılmalıdır.",
            )

        if vision.get("ferrule_or_lug_missing") == "yes":
            _add_finding(
                findings,
                "C",
                "FERRULE_OR_LUG_MISSING",
                "Çok telli (NYAF/H07V-K) kablolarda yüksük (ferrule) veya pabuç eksik",
                "K2",
                "TS EN 61439 / TS EN 60204-1",
                "Saçaklanan ince bakır teller temassızlık, ısınma ve fazlar arası ark riski doğurur.",
            )

        if vision.get("open_splices_in_ceiling") == "yes":
            _add_finding(
                findings,
                "B",
                "OPEN_CEILING_SPLICES",
                "Asma tavan üstü buatsız/klemenssiz dağınık bantlı ekler",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği",
                "Yangın riski; yanmaz buat ve Wago klemens ile toparlanmalıdır.",
            )

        thermal_damage = vision.get("thermal_damage") == "yes"
        loose_connection = vision.get("loose_connection") == "yes"
        legacy_thermal = vision.get("thermal_damage_or_loose_cables") == "yes"

        if thermal_damage:
            _add_finding(
                findings,
                "A",
                "THERMAL_DAMAGE",
                "Termal hasar: erime/kızarıklık/ark izi",
                "K2",
                "TS HD 60364-6 + EİT Yönetmeliği",
                "Isı/ark hasarı terminal, kablo veya bağlantı elemanında hasar demektir; yangın riski nedeniyle derhal revizyon gerekir.",
            )
        elif loose_connection:
            _add_finding(
                findings,
                "B",
                "LOOSE_CONNECTION",
                "Gevşek kablo/terminal bağlantısı",
                "K2",
                "TS HD 60364-6 + EİT Yönetmeliği",
                "Gevşek bağlantı ısınma ve kopma riski taşır; termal hasar yoksa B sınıfı revizyon uygundur.",
            )
        elif legacy_thermal:
            _add_finding(
                findings,
                "B",
                "THERMAL_OR_LOOSE_PANEL",
                "Termal hasar/gevşek bağlantı (ayrılanmadı)",
                "K2",
                "TS HD 60364-6 + EİT Yönetmeliği",
                "Eski görsel şemasında termal hasar ve gevşek bağlantı tek alanda toplandı; teyit sonrası A/B sınıfı netleştirilmelidir.",
            )
            neg_warnings.append(
                "NEGATİF KURAL: Termal hasar (A) ile sadece gevşek bağlantı (B) ayrı değerlendirilmelidir; eski tek alan teyit ister."
            )

        if vision.get("ip44_cover_missing") == "yes":
            _add_finding(
                findings,
                "B",
                "MISSING_IP44_COVER",
                "Islak hacimde (Zon 2 dışı) kapaksız IP20 priz kullanımı",
                "K2",
                "TS HD 60364-7-701",
                "En az IP44 kapaklı priz ve ek eşpotansiyel kuşaklama sağlanmalıdır.",
            )

        if vision.get("column_cable_visible") == "4mm2":
            _add_finding(
                findings,
                "B",
                "COLUMN_CABLE_4MM2",
                "Ana kolon kablosu 4 mm² (modern konut yükleri için yetersiz)",
                "K2",
                "EİT Yönetmeliği alt sınırı 4 mm² / Saha pratiği 6-10 mm²",
                "Yasal alt sınırı sağlasa da modern ankastre/klima yüklerinde ısınma riski taşır.",
                legal_vs_practice="saha_muhendisligi_pratigi",
            )

        if vision.get("rcd_300ma_visible") == "no" and not single_meter:
            _add_finding(
                findings,
                "B",
                "MISSING_300MA_FIRE_RCD",
                "Yapı bağlantı kutusu / sayaç panosunda 300 mA yangın koruma RCD yok",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği md. 18",
                "Çok sayaçlı yapılarda 300 mA selektif yangın koruma rölesi zorunludur (insan koruması değildir).",
            )

        if vision.get("oversize_lighting_fuse") == "yes":
            _add_finding(
                findings,
                "C",
                "OVERSIZE_LIGHTING_FUSE",
                "1.5 mm² aydınlatma hattında 16A/25A aşırı sigorta",
                "K2",
                "Elektrik İç Tesisleri Yönetmeliği",
                "1.5 mm² hatta sigorta B10 (10A) ile değiştirilmelidir.",
            )

        if vision.get("panel_labels_missing") == "yes":
            _add_finding(
                findings,
                "C",
                "MISSING_LABELS",
                "Pano sigorta etiketlemesi eksik",
                "K2",
                "TS HD 60364-5-51",
                "Hangi sigortanın hangi odaya/cihaza ait olduğu etiketlenmelidir.",
            )

        if vision.get("loose_sockets_visible") == "yes":
            _add_finding(
                findings,
                "C",
                "LOOSE_SOCKETS",
                "Gevşek priz / anahtar mekanizmaları",
                "K2",
                "Saha kontrolü",
                "Mekanik sabitleme ve klemens sıkma yapılmalıdır.",
            )

    # --- Evaluate Measurements (K1) ---
    if has_k1:
        earth_ohm = meas.get("earth_resistance_ohm")
        if earth_ohm is not None:
            if float(earth_ohm) > 20.0:
                _add_finding(
                    findings,
                    "B",
                    "HIGH_EARTH_RESISTANCE_PRACTICE",
                    f"Topraklama direnci {earth_ohm} Ohm (>20 Ohm saha pratik hedefi)",
                    "K1",
                    "Topraklamalar Yönetmeliği (TT RA*IΔn<=50V) + Saha Pratiği",
                    "20 Ohm yasal kritik sınır değil saha mühendisliği pratiğidir. TT/TN/IT sistemi, RCD tipi ve (TN'de) Zs ile birlikte değerlendirilmelidir.",
                    legal_vs_practice="saha_muhendisligi_pratigi",
                )
                neg_warnings.append(
                    "NEGATİF KURAL: 20 Ohm yasal kritik sınır değil; TT formülüne (R_A x IΔn <= 50 V, ıslak 25 V) ve TN/IT için Zs/IMD'ye göre değerlendirilmelidir."
                )
            elif float(earth_ohm) > 10.0:
                _add_finding(
                    findings,
                    "B",
                    "ELEVATED_EARTH_RESISTANCE",
                    f"Topraklama direnci {earth_ohm} Ohm (5-10 Ohm saha hedefinin üzerinde)",
                    "K1",
                    "Saha Mühendisliği Pratiği",
                    "Topraklama iyileştirmesi önerilir.",
                    legal_vs_practice="saha_muhendisligi_pratigi",
                )

        meger_mohm = meas.get("meger_insulation_mohm")
        if meger_mohm is not None and float(meger_mohm) < 1.0:
            _add_finding(
                findings,
                "A",
                "LOW_INSULATION_MEGER",
                f"Meger izolasyon direnci {meger_mohm} MΩ (<1 MΩ)",
                "K1",
                "TS HD 60364-6 (500V DC)",
                "Kablo yalıtımında nem, ezilme veya izolasyon bozulması var.",
            )

        rcd_test = str(meas.get("rcd_test_result", "")).lower()
        if rcd_test == "fail":
            _add_finding(
                findings,
                "A",
                "RCD_TEST_FAILED",
                "30 mA RCD kalibrasyonlu testte açmadı",
                "K1",
                "TS EN 61008-1",
                "Röle arızalı veya prizde sıfırlama / toprak kopukluğu var.",
            )
        elif rcd_test == "button_only":
            neg_warnings.append(
                "NEGATİF KURAL: Pano üzerindeki mekanik T butonuna basmak gerçek RCD doğrulaması "
                "(IΔn ve <300ms/<40ms açma süresi) değildir."
            )

        if meas.get("multimeter_claimed_as_meger"):
            neg_warnings.append(
                "NEGATİF KURAL: Normal multimetre ile faz-nötr ölçümü 500V DC Meger izolasyon testi yerine geçmez."
            )

        if meas.get("cca_fake_cable_confirmed"):
            _add_finding(
                findings,
                "A",
                "CCA_FAKE_CABLE",
                "CCA (Bakır Kaplı Alüminyum) sahte kablo doğrulandı",
                "K1",
                "TS EN 50525 / EİT Yönetmeliği",
                "Yüksek direnç, ısınma ve kırılma riski; kırmadan düzeltilemez.",
            )

        if meas.get("conduitless_wiring_confirmed"):
            _add_finding(
                findings,
                "A",
                "CONDUITLESS_WIRING",
                "Borusuz (doğrudan sıva altı) kablolama doğrulandı",
                "K1",
                "Elektrik İç Tesisleri Yönetmeliği",
                "Kablo yenilenemez ve korozyona açıktır.",
            )

    # --- Hard Context & Negative Rules ---
    if earthing in {"TN", "TN-S", "TN-C-S"} and meas.get("loop_impedance_zs_ohm") is None:
        neg_warnings.append(
            f"BAĞLAM KURALI ({earthing}): TN sistemde yalnızca toprak direnci yetmez; hata çevrim empedansı (Zs) ölçülmelidir."
        )
    if earthing == "IT" and not meas.get("imd_verified"):
        neg_warnings.append(
            "BAĞLAM KURALI (IT): IT sistemde izolasyon izleme cihazı (IMD) doğrulaması ve uzman mühendis değerlendirmesi şarttır."
        )
    if high_power_kw is not None and float(high_power_kw) >= 7.0 and "1F" in supply_phase:
        neg_warnings.append(
            f"YÜK KURALI ({high_power_kw} kW, 1F): 4 mm² / 16-20A evrensel değildir; cihaz etiketi esastır (6/10 mm² ve 32/40A gerekebilir)."
        )
    if context.get("brand_claimed_as_certificate"):
        neg_warnings.append(
            "NEGATİF KURAL: Bilinen kablo/şalt markası adı tek başına TSE/HAR sertifikası veya ürünün CCA olmadığı kanıtı değildir."
        )
    if install_status == "gecici_santiye":
        _add_finding(
            findings,
            "B",
            "TEMP_CONSTRUCTION_POWER",
            "Bina hala geçici / şantiye elektriği kullanıyor",
            "K3",
            "EİT Yönetmeliği + Abonelik Mevzuatı",
            "İskan ve bireysel mesken aboneliği teyidi olmadan yüksek hukuki/teknik risk taşır.",
        )

    # --- Deterministic Scoring ---
    cat_a = [f for f in findings if f["category"] == "A"]
    cat_b = [f for f in findings if f["category"] == "B"]
    cat_c = [f for f in findings if f["category"] == "C"]

    raw_score = 100 - (len(cat_a) * 35) - (len(cat_b) * 15) - (len(cat_c) * 4)
    score = max(0, raw_score)
    if len(cat_a) > 0 and score > 45:
        score = 45

    formula = f"100 - (Kat A:{len(cat_a)} x 35) - (Kat B:{len(cat_b)} x 15) - (Kat C:{len(cat_c)} x 4) = {score}"
    if len(cat_a) > 0:
        formula += " [Kat A Veto Tavanı: maks 45]"

    # --- Decision Gate (KARAR-1..4) ---
    rcd_unreadable = has_k2 and vision.get("rcd_30ma_type") == "unreadable"
    if only_k4:
        decision_code = "KARAR-4"
        status_label = "VERİ YETERSİZ (ASKIDA)"
        score_out: Optional[int] = None
        formula = "Yalnız K4 sözlü beyan var (0 teknik kanıt); puanlama askıda."
    elif len(cat_a) > 0 or score < 50:
        decision_code = "KARAR-3"
        status_label = "RİSKLİ - UZAK DURULMALI"
        score_out = score
    elif rcd_unreadable and not k1_complete:
        decision_code = "KARAR-4"
        status_label = "VERİ YETERSİZ (PANO KAPAĞI AÇILMALI + K1 ÖLÇÜM ŞART)"
        score_out = score
    elif len(cat_b) > 0 or len(cat_c) > 0 or score < 80:
        decision_code = "KARAR-2"
        status_label = "REVİZYON ŞART" if has_k1 else "REVİZYON ŞART (K1 ÖLÇÜM EKSİK)"
        if not k1_complete:
            status_label += " + K1 eksik"
        score_out = score
    elif not k1_complete:
        decision_code = "KARAR-4"
        status_label = "VERİ YETERSİZ (K1 ÖLÇÜM ŞART)"
        score_out = score
    elif (earthing in {"TN", "TN-S", "TN-C-S"} and meas.get("loop_impedance_zs_ohm") is None) or (earthing == "IT" and not meas.get("imd_verified")):
        decision_code = "KARAR-4"
        status_label = "VERİ YETERSİZ (SİSTEM KORUMA ÖLÇÜMÜ ŞART)"
        score_out = score
    else:
        decision_code = "KARAR-1"
        status_label = "GÜVENLİ"
        score_out = score

    return {
        "decision_code": decision_code,
        "status_label": status_label,
        "score": score_out,
        "score_formula": formula,
        "location_stamp": session.get("location_stamp", "UNKNOWN"),
        "context_resolved": {
            "facility_class": facility_class,
            "earthing_system": earthing,
            "installation_status": install_status,
            "supply_phase": supply_phase,
            "single_meter_building": single_meter,
        },
        "counts": {"A": len(cat_a), "B": len(cat_b), "C": len(cat_c)},
        "k1_complete": k1_complete,
        "missing_k1_fields": missing_k1,
        "findings": findings,
        "negative_rule_warnings": neg_warnings,
        "blind_spots": blind_spots,
        "disclaimer": MANDATORY_DISCLAIMER,
    }
