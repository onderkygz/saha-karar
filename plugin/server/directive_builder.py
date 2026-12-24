"""Tool-Driven Dynamic Vision Inspection Directive Builder (v4.0: Konut / Ticari / Endüstriyel)."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STANDARDS_DB_PATH = os.path.join(SCRIPT_DIR, "standards_db.json")

PHOTO_TYPES = {
    "pano": "Sigorta / Dağıtım Panosu",
    "priz": "Priz / Anahtar / CEE Endüstriyel Priz Bağlantısı",
    "sayac_kofre": "Sayaç Panosu / Ana Kofre / Kolon",
    "banyo_islak_hacim": "Banyo / Islak Hacim / Ticari Mutfak",
    "asma_tavan_buat": "Asma Tavan / Buat / Kablo Tavası",
    "endustriyel_pano_kompanzasyon": "Endüstriyel Makine / Kompanzasyon / TMŞ Panosu",
    "genel": "Genel Elektrik Tesisatı Görseli",
}


def _load_standards() -> Dict[str, Any]:
    with open(STANDARDS_DB_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def build_vision_directive(
    facility_class: str = "konut",
    photo_type: str = "pano",
    earthing_system: str = "TT",
) -> Dict[str, Any]:
    """Generate a laser-focused, zero-bloat AI inspection directive and JSON template."""
    db = _load_standards()
    fclass = str(facility_class or "konut").strip().lower()
    if fclass not in db["facility_classes"]:
        fclass = "konut"
    ptype = str(photo_type or "pano").strip().lower()
    if ptype not in PHOTO_TYPES:
        ptype = "genel"

    finfo = db["facility_classes"][fclass]
    steps: List[str] = []
    json_template: Dict[str, Any] = {"photo_path": "<dosya_yolu_veya_hash>"}

    if ptype in {"pano", "sayac_kofre", "endustriyel_pano_kompanzasyon", "genel"}:
        steps.extend(
            [
                "1. KORUMA ELEMANI (RCD / TMŞ): 30 mA RCD var mı? Üzerindeki dalga sembolü saf sinüs (~ = type_ac) mi, yoksa sinüs+darbeli DC (type_a) / type_b mi? AC Tipiyse inverter/pulsatil/elektronik yük kanıtı ayrı sor; kanıt yoksa yük tipi doğrulaması (C) gerekir. Çok sayaçlı binada/ticari tesiste 300 mA selektif yangın rölesi görünüyor mu?",
                "2. SİGORTA VE KESME KAPASİTESİ: Her sigortanın amper/tipini (B10, B16, C16, B20, C25, TMŞ) ve kesme kapasitesini (3kA/4.5kA/6kA/10kA) oku. Konutta hiç B10 aydınlatma sigortası yoksa işaretle.",
                "3. BARA VE ORTAK NÖTR: Mavi nötr barasındaki kablo sayısını aktif sigorta sayısıyla kıyasla; sarı-yeşil toprak (PE) barası dolu mu, barasız çıplak bakır burgu veya sıfırlama köprüsü var mı?",
                "4. RENK KODU (TS HD 308 S2): Faz (Kahverengi/Siyah/Gri), Nötr (Mavi), PE (Sarı-Yeşil). Sarı-yeşil kablo faz/köprü yapılmışsa DERHAL Kat A işaretle.",
                "5. FİZİKSEL VE ZAYIF AKIM AYRIMI: Termal hasar (erime/kızarıklık/ark izi) ile sadece gevşek bağlantıyı ayrı işaretle; ikisini tek 'evet' gönderme. Yüksüksüz çok telli tel, paslanma veya 230V pano içinde TV splitter / CAT6 / modem adaptörü var mı?",
            ]
        )
        json_template.update(
            {
                "rcd_30ma_type": "type_a | type_ac | type_b | missing | unreadable",
                "rcd_300ma_visible": "yes | no | unreadable",
                "active_fuse_count": 0,
                "neutral_bar_blue_wire_count": None,
                "earth_bar_populated": "yes | no | unreadable",
                "yellow_green_used_as_live_bridge": "yes | no | unreadable",
                "bare_twisted_copper_busbar": "yes | no | unreadable",
                "low_voltage_in_power_panel": "yes | no | unreadable",
                "color_code_violation_ts_hd_308": "yes | no | unreadable",
                "thermal_damage_or_loose_cables": "yes | no | unreadable",
                "missing_b10_lighting_breakers": "yes | no | unreadable",
                "panel_labels_missing": "unreadable",
                "loose_sockets_visible": "unreadable",
                "thermal_damage": "unreadable",
                "loose_connection": "unreadable",
                "inverter_or_pulsed_load_evidence": "unreadable",
                "column_cable_visible": "unreadable",
            }
        )

    if ptype == "endustriyel_pano_kompanzasyon" or fclass == "endustriyel":
        steps.extend(
            [
                "6. ENDÜSTRİYEL PANO (TS EN 61439 / 60204-1): Metal kapak-gövde topraklama köprüsü, yüksük/pabuç, MKS/termik röle, acil stop/LOTO kilidi, pano IP koruması ve tek-hat şeması var mı?",
                "7. KOMPANZASYON / SPD: Parafudr (SPD) durum penceresi yeşil mi kırmızı mı? Kondansatörlerde şişme/yağ sızıntısı veya kontaktör yanığı var mı?",
            ]
        )
        json_template.update(
            {
                "industrial_door_earth_strap_missing": "yes | no | unreadable",
                "spd_fault_red_indicator": "yes | no | unreadable",
                "capacitor_swollen_or_leaking": "yes | no | unreadable",
                "ferrule_or_lug_missing": "yes | no | unreadable",
            }
        )

    if ptype == "priz":
        steps.extend(
            [
                "1. PRİZ TİPİ VE STANDART: Tip F Schuko (TR/AB TS 40, 230V/16A) mi, yoksa endüstriyel CEE (IEC 60309: Kırmızı 400V / Mavi 230V) mi?",
                "2. KLEMENS BAĞLANTI DOĞRULUĞU: Orta topraklama (PE/E) terminalinde KESİNLİKLE sarı-yeşil mi var? E klemensine faz/kırmızı bağlanmışsa veya N-PE sıfırlama köprüsü varsa DERHAL Kat A işaretle.",
                "3. RENK VE GÖRECELİ KESİT: Mavi nötr kablosu mevcut mu (iki siyah kablo ihlaldir)? İletkenler göreceli olarak priz için yeterli (min. 2.5 mm² beklenen) görünüyor mu? Kesin mm² tahmin etme.",
                "4. MEKANİK VE YALITIM: Klemens dışında çıplak bakır görünüyor mu? Alev yaymayan sıva altı plastik kasa mevcut mu? Yakında doğalgaz fleks hortumu veya ıslak yüzey var mı?",
            ]
        )
        json_template.update(
            {
                "rcd_30ma_type": "unreadable",
                "zeroing_bridge_visible": "yes | no | unreadable",
                "socket_wrong_phase_to_earth_terminal": "yes | no | unreadable",
                "socket_missing_blue_neutral_wire": "yes | no | unreadable",
                "socket_exposed_bare_copper": "yes | no | unreadable",
                "socket_missing_plastic_box": "yes | no | unreadable",
                "socket_near_gas_pipe": "yes | no | unreadable",
                "color_code_violation_ts_hd_308": "yes | no | unreadable",
            }
        )

    if ptype == "banyo_islak_hacim":
        steps.extend(
            [
                "1. ZON 0/1/2 MESAFESİ (TS HD 60364-7-701): Priz küvet/duş teknesi içinde (Zon 0), üstünde (Zon 1) veya dış sınırından yatay 60 cm (Zon 2) içinde mi? Öyleyse IP44 kapaklı olsa dahi Kat A yasak!",
                "2. IP KORUMA: Zon 2 dışındaki priz kapaklı IP44 (ticari mutfakta IP55/IP65) mi, yoksa kapaksız IP20 mi?",
            ]
        )
        json_template.update(
            {
                "rcd_30ma_type": "unreadable",
                "bathroom_socket_within_60cm_zone": "yes | no | unreadable",
                "ip44_cover_missing": "yes | no | unreadable",
            }
        )

    if ptype == "asma_tavan_buat":
        steps.extend(
            [
                "1. EK VE BUAT: Açıkta bantlı ek veya sarkmış klemenssiz kablo var mı (Wago/yanmaz buat şart)?",
                "2. KUVVETLİ / ZAYIF AKIM: 230V enerji kabloları ile CAT6/fiber/TV kabloları aynı boru/tavada mı?",
            ]
        )
        json_template.update(
            {
                "rcd_30ma_type": "unreadable",
                "open_splices_in_ceiling": "yes | no | unreadable",
                "low_voltage_in_power_panel": "yes | no | unreadable",
            }
        )

    return {
        "directive_version": "4.0.1",
        "facility_class": fclass,
        "facility_label": finfo["label"],
        "photo_type": ptype,
        "photo_type_label": PHOTO_TYPES[ptype],
        "earthing_system": earthing_system,
        "min_breaker_ka": finfo["breaker_breaking_capacity_min_ka"],
        "applicable_regulations": finfo["core_regulations"],
        "ai_vision_steps": steps,
        "strict_anti_hallucination_rules": [
            "Yalnızca fotoğrafta doğrudan görülen alanları doldur; görülemeyen/kapalı/bulanık her alanı 'unreadable' veya null bırak.",
            "Fotoğraftan kumpas/baskı yazısı olmadan kesin kablo kesiti (mm²), topraklama Ohm, Zs, Meger MΩ veya RCD açma süresi (ms) TAHMİN ETME.",
            "Termal hasar (erime/kızarıklık/ark izi) ile sadece gevşek bağlantıyı ayır; ikisini tek 'evet' olarak gönderme.",
            "AC Tipi RCD için inverter/pulsatil/elektronik yük kanıtını ayrı alanda belirt; kanıt yoksa yük tipi teyidi gerektiğini işaretle.",
            "Pano etiketi, gevşek priz veya kablo kesiti görünmüyorsa 'unreadable' bırak; 'no' varsayma.",
            "Analizi bitirdiğinde aşağıdaki json_template yapısını doldurup doğrudan submit_visual_and_measurement_evidence aracına gönder.",
        ],
        "json_template_to_submit": json_template,
    }
