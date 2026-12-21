package com.freedomfighter.readerspoems.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextIndent
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

val rowPadH = 28.dp
val rowPadV = 18.dp
val tileGap = 12.dp
val tileCorner = 18.dp

val LocalInTile = compositionLocalOf { false }

data class CardEdges(val start: Boolean = true, val end: Boolean = true)
val LocalCardEdges = compositionLocalOf { CardEdges() }

@Composable
fun Side(start: Boolean = true, end: Boolean = true, content: @Composable () -> Unit) {
    CompositionLocalProvider(LocalCardEdges provides CardEdges(start, end), content = content)
}

@Composable
fun listBottom(extra: Dp = 16.dp): Dp =
    WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding() + extra

@Composable
fun T(
    text: String,
    modifier: Modifier = Modifier,
    size: TextUnit = LocalTypo.current.tile,
    color: Color = LocalColors.current.fg,
    align: TextAlign = TextAlign.Start,
    maxLines: Int = Int.MAX_VALUE,
    lineHeightMul: Float = 1.25f,
    poemFace: Boolean = false,
) {
    val typo = LocalTypo.current
    BasicText(
        text = text,
        modifier = modifier,
        style = TextStyle(
            color = color,
            fontFamily = if (poemFace) typo.poemFamily else typo.uiFamily,
            fontWeight = if (poemFace) typo.poemWeight else typo.uiWeight,
            fontSize = size,
            lineHeight = size * lineHeightMul,
            textAlign = align,
        ),
        maxLines = maxLines,
        overflow = TextOverflow.Ellipsis,
    )
}

@Composable
fun VerseLine(text: String, modifier: Modifier = Modifier) {
    val typo = LocalTypo.current
    val colors = LocalColors.current
    // Hanging indent so a long verse wrapping on a narrow screen never looks like a new verse line
    val hang = (typo.verse.value * 1.45f).sp
    BasicText(
        text = text,
        modifier = modifier.fillMaxWidth(),
        style = TextStyle(
            color = colors.fg,
            fontFamily = typo.poemFamily,
            fontWeight = typo.poemWeight,
            fontSize = typo.verse,
            lineHeight = typo.verse * 1.56f,
            textAlign = TextAlign.Start,
            textIndent = TextIndent(firstLine = 0.sp, restLine = hang),
        ),
    )
}

@Composable
fun Small(
    text: String,
    modifier: Modifier = Modifier,
    color: Color = LocalColors.current.dim,
    maxLines: Int = 2,
    align: TextAlign = TextAlign.Start,
) = T(text, modifier, size = LocalTypo.current.small, color = color, maxLines = maxLines, align = align)

@Composable
fun Rule(modifier: Modifier = Modifier, color: Color = LocalColors.current.rule) {
    if (LocalColors.current.tiles) {
        Spacer(modifier.height(4.dp))
        return
    }
    val c = color
    Canvas(modifier.fillMaxWidth().height(1.dp)) { drawRect(c) }
}

fun Modifier.noRippleClickable(enabled: Boolean = true, onClick: () -> Unit): Modifier = this.then(
    Modifier.clickable(
        interactionSource = MutableInteractionSource(),
        indication = null,
        enabled = enabled,
        onClick = onClick,
    )
)

@Composable
fun TextRow(
    text: String,
    modifier: Modifier = Modifier,
    inverted: Boolean = false,
    secondary: String? = null,
    size: TextUnit = LocalTypo.current.tile,
    onClick: (() -> Unit)? = null,
) {
    val colors = LocalColors.current
    val tiles = colors.tiles
    val inTile = LocalInTile.current
    val edges = LocalCardEdges.current
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val bg = when {
        inverted -> colors.accent
        tiles && pressed && onClick != null -> colors.press
        tiles && !inTile -> colors.tile
        else -> Color.Transparent
    }
    val fg = if (inverted) colors.onAccent else colors.fg
    val dim = if (inverted) colors.onAccent.copy(alpha = 0.6f) else colors.dim
    val startGap = if (edges.start) tileGap else tileGap / 2
    val endGap = if (edges.end) tileGap else tileGap / 2
    val shape = if (tiles && !inTile) {
        Modifier
            .padding(start = startGap, end = endGap, top = 4.dp, bottom = 4.dp)
            .clip(RoundedCornerShape(tileCorner))
    } else Modifier

    Column(
        modifier
            .fillMaxWidth()
            .then(shape)
            .background(bg)
            .then(
                if (onClick != null) Modifier.clickable(interactionSource = interaction, indication = null, onClick = onClick)
                else Modifier
            )
            .padding(
                horizontal = if (tiles && !inTile) rowPadH - tileGap else rowPadH,
                vertical = rowPadV * 0.72f,
            )
    ) {
        T(text, size = size, color = fg, maxLines = 1)
        if (secondary != null) Small(secondary, color = dim, maxLines = 1)
    }
}

@Composable
fun ScreenTitle(
    title: String,
    onBack: (() -> Unit)?,
    trailing: String? = null,
    onTrailing: (() -> Unit)? = null,
    onTitle: (() -> Unit)? = null,
    middle: (@Composable () -> Unit)? = null,
    drawRule: Boolean = true,
) {
    val colors = LocalColors.current
    Row(
        Modifier
            .fillMaxWidth()
            .windowInsetsPadding(WindowInsets.statusBars)
            .padding(horizontal = rowPadH, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Row(
            Modifier.weight(1f).then(
                when {
                    onBack != null -> Modifier.noRippleClickable(onClick = onBack)
                    onTitle != null -> Modifier.noRippleClickable(onClick = onTitle)
                    else -> Modifier
                }
            ),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            if (onBack != null) {
                T("←", size = LocalTypo.current.title, color = colors.dim)
                Spacer(Modifier.padding(horizontal = 8.dp))
            }
            T(title, size = LocalTypo.current.title, color = colors.dim, maxLines = 1)
        }
        if (middle != null) {
            middle()
        }
        if (trailing != null) {
            T(
                trailing,
                Modifier
                    .padding(start = 16.dp)
                    .then(if (onTrailing != null) Modifier.noRippleClickable(onClick = onTrailing) else Modifier),
                size = LocalTypo.current.title,
                color = colors.dim,
                align = TextAlign.End,
            )
        }
    }
    if (drawRule) Rule()
}

@Composable
fun Page(content: @Composable () -> Unit) {
    Box(Modifier.fillMaxSize().background(LocalColors.current.bg)) { content() }
}

data class MenuItem(val label: String, val secondary: String? = null, val action: () -> Unit)

@Composable
fun TextMenu(
    title: String?,
    items: List<MenuItem>,
    onDismiss: () -> Unit,
    footer: List<MenuItem> = emptyList(),
) {
    val colors = LocalColors.current
    BackHandler(onBack = onDismiss)
    Box(
        Modifier
            .fillMaxSize()
            .background(colors.bg.copy(alpha = 0.62f))
            .noRippleClickable(onClick = onDismiss)
    ) {
        val tiles = colors.tiles
        CompositionLocalProvider(LocalInTile provides true) {
            Column(
                Modifier
                    .align(Alignment.BottomCenter)
                    .fillMaxWidth()
                    .then(
                        if (tiles) Modifier.padding(horizontal = tileGap).clip(RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp))
                        else Modifier
                    )
                    .background(if (tiles) colors.tile else colors.bg)
                    .noRippleClickable { }
                    .windowInsetsPadding(WindowInsets.navigationBars)
            ) {
                if (tiles) Spacer(Modifier.height(10.dp)) else Rule(color = colors.fg)
                if (title != null) {
                    Small(title, Modifier.padding(horizontal = rowPadH).padding(top = 14.dp, bottom = 2.dp))
                }
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    items.forEach { item ->
                        TextRow(item.label, secondary = item.secondary) {
                            onDismiss()
                            item.action()
                        }
                    }
                    if (footer.isNotEmpty()) {
                        if (tiles) {
                            if (items.isNotEmpty()) {
                                Canvas(Modifier.fillMaxWidth().padding(horizontal = rowPadH, vertical = 6.dp).height(1.dp)) {
                                    drawRect(colors.press)
                                }
                            }
                        } else {
                            Rule(Modifier.padding(vertical = 6.dp))
                        }
                        footer.forEach { item ->
                            TextRow(item.label, secondary = item.secondary, size = LocalTypo.current.title) {
                                onDismiss()
                                item.action()
                            }
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                }
            }
        }
    }
}
