package com.freedomfighter.readerspoems.ui

import android.app.Activity
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.sp
import androidx.core.view.WindowCompat
import com.freedomfighter.readerspoems.R
import com.freedomfighter.readerspoems.data.FontChoice
import com.freedomfighter.readerspoems.data.Palettes
import com.freedomfighter.readerspoems.data.Settings
import com.freedomfighter.readerspoems.data.TextSize
import com.freedomfighter.readerspoems.data.ThemeMode

data class ReaderColors(
    val bg: Color,
    val fg: Color,
    val accent: Color = fg,
    val onAccent: Color = bg,
    val tile: Color = bg,
    val tile2: Color = bg,
    val press: Color = bg,
    val tiles: Boolean = false,
    val paper: Boolean = false,
) {
    val dim: Color get() = fg.copy(alpha = if (paper) 0.58f else 0.55f)
    val rule: Color get() = fg.copy(alpha = if (paper) 0.16f else 0.22f)
    val isDark: Boolean get() = bg.luminance() < 0.5f
}

private fun Color.luminance(): Float = 0.299f * red + 0.587f * green + 0.114f * blue

data class ReaderTypography(
    val uiFamily: FontFamily,
    val uiWeight: FontWeight,
    val poemFamily: FontFamily,
    val poemWeight: FontWeight,
    val tile: TextUnit,
    val verse: TextUnit,
) {
    val small: TextUnit get() = tile * 0.60f
    val title: TextUnit get() = tile * 0.78f
    val poemTitle: TextUnit get() = verse * 1.24f
}

val RobotoFamily = FontFamily(
    Font(R.font.roboto_light, FontWeight.Light),
    Font(R.font.roboto_bold, FontWeight.Bold),
)
val LiterataFamily = FontFamily(
    Font(R.font.literata_regular, FontWeight.Normal),
    Font(R.font.literata_bold, FontWeight.Bold),
)
val RobotoMonoFamily = FontFamily(
    Font(R.font.roboto_mono_regular, FontWeight.Normal),
    Font(R.font.roboto_mono_bold, FontWeight.Bold),
)

val LocalColors = compositionLocalOf { ReaderColors(Color.Black, Color.White) }
val LocalTypo = compositionLocalOf {
    ReaderTypography(RobotoFamily, FontWeight.Light, LiterataFamily, FontWeight.Normal, 26.sp, 19.sp)
}

@Composable
fun ReaderTheme(settings: Settings, content: @Composable () -> Unit) {
    val systemDark = isSystemInDarkTheme()
    val p = Palettes.of(settings.theme, systemDark)
    val colors = ReaderColors(
        bg = Color(p.bg),
        fg = Color(p.fg),
        accent = Color(p.accent),
        onAccent = Color(p.onAccent),
        tile = Color(p.tile),
        tile2 = Color(p.tile2),
        press = Color(p.press),
        tiles = p.tiles,
        paper = p.paper,
    )
    val (poemFamily, poemWeight) = when (settings.font) {
        FontChoice.SERIF -> LiterataFamily to FontWeight.Normal
        FontChoice.SANS -> RobotoFamily to FontWeight.Light
        FontChoice.MONO -> RobotoMonoFamily to FontWeight.Normal
    }
    val (tileSize, verseSize) = when (settings.textSize) {
        TextSize.SMALL -> 23.sp to 15.sp
        TextSize.MEDIUM -> 26.sp to 17.sp
        TextSize.LARGE -> 30.sp to 20.sp
    }
    val typo = ReaderTypography(
        uiFamily = RobotoFamily,
        uiWeight = FontWeight.Light,
        poemFamily = poemFamily,
        poemWeight = poemWeight,
        tile = tileSize,
        verse = verseSize,
    )

    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as? Activity)?.window ?: return@SideEffect
            val controller = WindowCompat.getInsetsController(window, view)
            controller.isAppearanceLightStatusBars = !colors.isDark
            controller.isAppearanceLightNavigationBars = !colors.isDark
        }
    }

    CompositionLocalProvider(
        LocalColors provides colors,
        LocalTypo provides typo,
        content = content,
    )
}

@Composable
fun themeName(m: ThemeMode): String = stringResource(
    when (m) {
        ThemeMode.PAPER -> R.string.theme_paper
        ThemeMode.DARK -> R.string.theme_dark
        ThemeMode.LIGHT -> R.string.theme_light
        ThemeMode.SYSTEM -> R.string.theme_system
        ThemeMode.LAVANDE -> R.string.theme_lavande
        ThemeMode.SAUGE -> R.string.theme_sauge
        ThemeMode.NORDIQUE -> R.string.theme_nordique
        ThemeMode.TERRACOTTA -> R.string.theme_terracotta
        ThemeMode.COQUETTE -> R.string.theme_coquette
        ThemeMode.MILITANTE -> R.string.theme_militante
        ThemeMode.TORRIDE -> R.string.theme_torride
        ThemeMode.NATURE -> R.string.theme_nature
    }
)

@Composable
fun fontName(f: FontChoice): String = stringResource(
    when (f) {
        FontChoice.SERIF -> R.string.font_serif
        FontChoice.SANS -> R.string.font_sans
        FontChoice.MONO -> R.string.font_mono
    }
)

@Composable
fun sizeName(s: TextSize): String = stringResource(
    when (s) {
        TextSize.SMALL -> R.string.size_small
        TextSize.MEDIUM -> R.string.size_medium
        TextSize.LARGE -> R.string.size_large
    }
)
