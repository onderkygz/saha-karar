package com.dijitalabi.sahakarar.ui.measurement

/**
 * Ölçüm ve fotoğraf türü seçenekleri (F3-C A4 güvenli modülerleştirme).
 * Saf Kotlin; Compose bağımlılığı yoktur. MainScreen ve kartlar tarafından paylaşılır.
 */

internal val photoTypeOptions = listOf(
    "pano" to "Pano",
    "priz" to "Priz",
    "sayac_kofre" to "Sayaç",
    "banyo_islak_hacim" to "Islak",
    "asma_tavan_buat" to "Buat",
    "endustriyel_pano_kompanzasyon" to "Endüstriyel",
)

internal val earthingOptions = listOf(
    "TT" to "TT",
    "TN-S" to "TN-S",
    "TN-C-S" to "TN-C-S",
    "IT" to "IT",
)

internal val phaseOptions = listOf(
    "1F_230V" to "1F 230V",
    "3F_400V" to "3F 400V",
)

internal val rcdOptions = listOf(
    "" to "Ölçülmedi",
    "pass" to "RCD Geçti",
    "fail" to "RCD Kaldı",
)

internal fun photoTypeLabel(value: String): String = when (value) {
    "priz" -> "Priz / Anahtar"
    "sayac_kofre" -> "Sayaç / Kofre"
    "banyo_islak_hacim" -> "Banyo / Islak Hacim"
    "asma_tavan_buat" -> "Asma Tavan / Buat"
    "endustriyel_pano_kompanzasyon" -> "Endüstriyel Pano"
    else -> "Sigorta Panosu"
}
