package com.dijitalabi.sahakarar.ui.theme

import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

// Onaylanan 10 Renkli Palet (Başka dış renk kullanılmaz)
val PaletteParchment = Color(0xFFE4E1B3)      // #1
val PaletteObsidian = Color(0xFF171C15)       // #2
val PaletteStone = Color(0xFF7D7960)          // #3
val PaletteDeepOlive = Color(0xFF2B3028)      // #4
val PaletteSand = Color(0xFFC9C59A)           // #5
val PaletteParchmentCard = Color(0xFFE3E1AB)  // #6
val PaletteUmber = Color(0xFF564F38)          // #7
val PaletteSage = Color(0xFFA4A07C)           // #8
val PaletteEspresso = Color(0xFF433B25)       // #9
val PaletteBrass = Color(0xFFA8995A)          // #10

@Immutable
data class SahaPalette(
    val isDark: Boolean,
    val background: Color,
    val cardPrimary: Color,
    val cardSecondary: Color,
    val recessedWell: Color,
    val displayScreen: Color,
    val displayText: Color,
    val displayAccent: Color,
    val displayBorder: Color,
    val inkPrimary: Color,
    val inkMuted: Color,
    val borderStrong: Color,
    val borderSoft: Color,
    val shadowColor: Color,
    val accent: Color,
    val onAccent: Color,
    val chipSelectedBg: Color,
    val chipSelectedInk: Color,
    val chipSelectedBorder: Color,
    val chipBg: Color,
    val chipInk: Color,
    val chipBorder: Color,
    val darkBtnBg: Color,
    val darkBtnInk: Color,
    val btnDisabledBg: Color,
    val btnDisabledInk: Color,
    val btnDisabledBorder: Color,
    val badgeMissingBg: Color,
    val badgeMissingInk: Color,
    val badgeCompleteBg: Color,
    val badgeCompleteInk: Color,
    val canvasBg: Color,
    val canvasGrid: Color,
    val canvasDivider: Color,
    val canvasStroke: Color,
    val canvasActiveStroke: Color,
    val tickInactive: Color,
    val tickActive: Color,
    val ledIdle: Color,
    val ledActive: Color,
)

// Konsept 2: Gündüz Dokunsal Saha Cihazı Minimalizmi (Dieter Rams / Mat 2D)
val LightHardwarePalette = SahaPalette(
    isDark = false,
    background = PaletteSand,
    cardPrimary = PaletteParchmentCard,
    cardSecondary = PaletteParchment,
    recessedWell = PaletteParchment,
    displayScreen = PaletteDeepOlive,
    displayText = PaletteParchment,
    displayAccent = PaletteBrass,
    displayBorder = PaletteObsidian,
    inkPrimary = PaletteObsidian,
    inkMuted = PaletteUmber,
    borderStrong = PaletteDeepOlive,
    borderSoft = PaletteStone,
    shadowColor = PaletteUmber,
    accent = PaletteBrass,
    onAccent = PaletteObsidian,
    chipSelectedBg = PaletteEspresso,
    chipSelectedInk = PaletteParchment,
    chipSelectedBorder = PaletteObsidian,
    chipBg = PaletteParchment,
    chipInk = PaletteDeepOlive,
    chipBorder = PaletteStone,
    darkBtnBg = PaletteDeepOlive,
    darkBtnInk = PaletteParchment,
    btnDisabledBg = PaletteSage,
    btnDisabledInk = PaletteDeepOlive,
    btnDisabledBorder = PaletteStone,
    badgeMissingBg = PaletteBrass,
    badgeMissingInk = PaletteObsidian,
    badgeCompleteBg = PaletteParchment,
    badgeCompleteInk = PaletteObsidian,
    canvasBg = PaletteParchment,
    canvasGrid = PaletteSage,
    canvasDivider = PaletteUmber,
    canvasStroke = PaletteObsidian,
    canvasActiveStroke = PaletteEspresso,
    tickInactive = PaletteSage,
    tickActive = PaletteDeepOlive,
    ledIdle = PaletteStone,
    ledActive = PaletteBrass,
)

// Konsept 3: Gece / Pano Odası Koyu Saha Kokpiti (Ters Polarite)
val DarkCockpitPalette = SahaPalette(
    isDark = true,
    background = PaletteObsidian,
    cardPrimary = PaletteDeepOlive,
    cardSecondary = PaletteObsidian,
    recessedWell = PaletteObsidian,
    displayScreen = PaletteObsidian,
    displayText = PaletteParchment,
    displayAccent = PaletteBrass,
    displayBorder = PaletteUmber,
    inkPrimary = PaletteParchment,
    inkMuted = PaletteSage,
    borderStrong = PaletteUmber,
    borderSoft = PaletteStone,
    shadowColor = PaletteObsidian,
    accent = PaletteBrass,
    onAccent = PaletteObsidian,
    chipSelectedBg = PaletteBrass,
    chipSelectedInk = PaletteObsidian,
    chipSelectedBorder = PaletteParchment,
    chipBg = PaletteEspresso,
    chipInk = PaletteParchment,
    chipBorder = PaletteUmber,
    darkBtnBg = PaletteEspresso,
    darkBtnInk = PaletteParchment,
    btnDisabledBg = PaletteDeepOlive,
    btnDisabledInk = PaletteStone,
    btnDisabledBorder = PaletteUmber,
    badgeMissingBg = PaletteEspresso,
    badgeMissingInk = PaletteParchment,
    badgeCompleteBg = PaletteBrass,
    badgeCompleteInk = PaletteObsidian,
    canvasBg = PaletteObsidian,
    canvasGrid = PaletteUmber,
    canvasDivider = PaletteStone,
    canvasStroke = PaletteParchment,
    canvasActiveStroke = PaletteBrass,
    tickInactive = PaletteUmber,
    tickActive = PaletteBrass,
    ledIdle = PaletteUmber,
    ledActive = PaletteBrass,
)

val LocalSahaPalette = staticCompositionLocalOf { LightHardwarePalette }
