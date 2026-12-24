package com.dijitalabi.sahakarar.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.ReadOnlyComposable

private val SahaLightColorScheme = lightColorScheme(
    primary = PaletteObsidian,
    onPrimary = PaletteParchment,
    primaryContainer = PaletteBrass,
    onPrimaryContainer = PaletteObsidian,
    secondary = PaletteEspresso,
    onSecondary = PaletteParchment,
    secondaryContainer = PaletteSand,
    onSecondaryContainer = PaletteObsidian,
    tertiary = PaletteUmber,
    onTertiary = PaletteParchment,
    background = PaletteSand,
    onBackground = PaletteObsidian,
    surface = PaletteParchmentCard,
    onSurface = PaletteObsidian,
    surfaceVariant = PaletteParchment,
    onSurfaceVariant = PaletteUmber,
    outline = PaletteDeepOlive,
    outlineVariant = PaletteStone,
    error = PaletteEspresso,
    onError = PaletteParchment,
)

private val SahaDarkColorScheme = darkColorScheme(
    primary = PaletteBrass,
    onPrimary = PaletteObsidian,
    primaryContainer = PaletteEspresso,
    onPrimaryContainer = PaletteParchment,
    secondary = PaletteSand,
    onSecondary = PaletteObsidian,
    secondaryContainer = PaletteDeepOlive,
    onSecondaryContainer = PaletteParchment,
    tertiary = PaletteSage,
    onTertiary = PaletteObsidian,
    background = PaletteObsidian,
    onBackground = PaletteParchment,
    surface = PaletteDeepOlive,
    onSurface = PaletteParchment,
    surfaceVariant = PaletteEspresso,
    onSurfaceVariant = PaletteSage,
    outline = PaletteUmber,
    outlineVariant = PaletteStone,
    error = PaletteBrass,
    onError = PaletteObsidian,
)

object SahaTheme {
    val colors: SahaPalette
        @Composable
        @ReadOnlyComposable
        get() = LocalSahaPalette.current
}

@Composable
fun SahaKararTheme(
    darkTheme: Boolean = false,
    content: @Composable () -> Unit,
) {
    val palette = if (darkTheme) DarkCockpitPalette else LightHardwarePalette
    val colorScheme = if (darkTheme) SahaDarkColorScheme else SahaLightColorScheme
    CompositionLocalProvider(LocalSahaPalette provides palette) {
        MaterialTheme(
            colorScheme = colorScheme,
            typography = Typography,
            content = content,
        )
    }
}
