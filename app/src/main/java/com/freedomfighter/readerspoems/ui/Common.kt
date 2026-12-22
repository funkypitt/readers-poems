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
import androidx.compose.foundation.layout.size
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
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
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
fun VerseLine(text: String, prose: Boolean = false, modifier: Modifier = Modifier) {
    val typo = LocalTypo.current
    val colors = LocalColors.current
    if (prose) {
        BasicText(
            text = text.trim(),
            modifier = modifier.fillMaxWidth(),
            style = TextStyle(
                color = colors.fg,
                fontFamily = typo.poemFamily,
                fontWeight = typo.poemWeight,
                fontSize = typo.verse,
                lineHeight = typo.verse * 1.58f,
                textAlign = TextAlign.Start,
            ),
        )
        return
    }
    var emCount = 0
    var idx = 0
    while (idx < text.length && text[idx] == '\u2003') {
        emCount++
        idx++
    }
    val clampedEm = emCount.coerceAtMost(5)
    val clean = if (idx > 0) text.substring(idx) else text
    val firstIndent = (typo.verse.value * 0.95f * clampedEm).sp
    // Hanging indent so a long verse wrapping on a narrow screen never looks like a new verse line
    val hang = (typo.verse.value * (0.95f * clampedEm + 1.45f)).sp
    BasicText(
        text = clean,
        modifier = modifier.fillMaxWidth(),
        style = TextStyle(
            color = colors.fg,
            fontFamily = typo.poemFamily,
            fontWeight = typo.poemWeight,
            fontSize = typo.verse,
            lineHeight = typo.verse * 1.56f,
            textAlign = TextAlign.Start,
            textIndent = TextIndent(firstLine = firstIndent, restLine = hang),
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
fun DiscreetThemeButton(
    contentDesc: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val ink = LocalColors.current.dim.copy(alpha = 0.72f)
    Box(
        modifier
            .semantics {
                contentDescription = contentDesc
                role = Role.Button
            }
            .noRippleClickable(onClick = onClick)
            .padding(start = 8.dp, end = 2.dp, top = 6.dp, bottom = 6.dp),
        contentAlignment = Alignment.Center,
    ) {
        // Crisp 13.5dp vector half-shaded contrast emblem (◐), matched to ⋯ visual weight
        Canvas(Modifier.size(13.5.dp)) {
            val r = size.minDimension / 2f
            val center = Offset(size.width / 2f, size.height / 2f)
            val strokeW = 1.05.dp.toPx()
            drawCircle(
                color = ink,
                radius = r - strokeW / 2f,
                center = center,
                style = Stroke(width = strokeW),
            )
            drawArc(
                color = ink,
                startAngle = 90f,
                sweepAngle = 180f,
                useCenter = true,
                topLeft = Offset(center.x - r + strokeW / 2f, center.y - r + strokeW / 2f),
                size = Size((r - strokeW / 2f) * 2f, (r - strokeW / 2f) * 2f),
            )
        }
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
    insetRule: Boolean = false,
) {
    val colors = LocalColors.current
    val topInset = if (colors.paper) Modifier else Modifier.windowInsetsPadding(WindowInsets.statusBars)
    Row(
        Modifier
            .fillMaxWidth()
            .then(topInset)
            .padding(horizontal = rowPadH, vertical = if (colors.paper) 13.dp else 14.dp),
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
            T(
                text = title,
                size = if (colors.paper) LocalTypo.current.title * 0.90f else LocalTypo.current.title,
                color = colors.dim,
                maxLines = 1,
                poemFace = colors.paper,
            )
        }
        if (middle != null) {
            middle()
        }
        if (trailing != null) {
            T(
                trailing,
                Modifier
                    .padding(start = 14.dp)
                    .then(if (onTrailing != null) Modifier.noRippleClickable(onClick = onTrailing) else Modifier),
                size = LocalTypo.current.title,
                color = colors.dim,
                align = TextAlign.End,
            )
        }
    }
    if (drawRule) {
        if (insetRule) {
            Rule(Modifier.padding(horizontal = rowPadH))
        } else {
            Rule()
        }
    }
}

@Composable
fun Page(content: @Composable () -> Unit) {
    val colors = LocalColors.current
    if (!colors.paper) {
        Box(
            Modifier
                .fillMaxSize()
                .background(colors.bg)
                .windowInsetsPadding(WindowInsets.navigationBars),
        ) { content() }
        return
    }
    // Book-page framing: warm fore-edge surround, stacked-leaf lines, gutter shadow & laid-paper vergures
    val surround = colors.tile2
    val leaf = colors.bg
    val ink = colors.fg
    Box(
        Modifier
            .fillMaxSize()
            .background(surround)
            .windowInsetsPadding(WindowInsets.statusBars)
            .windowInsetsPadding(WindowInsets.navigationBars)
            .padding(start = 7.dp, end = 10.dp, top = 4.dp, bottom = 6.dp)
            .drawBehind {
                val w = size.width
                val h = size.height
                val corner = CornerRadius(2.5.dp.toPx(), 2.5.dp.toPx())
                // Stacked pages visible along the right fore-edge and bottom edge
                val step1 = 2.2.dp.toPx()
                val step2 = 4.2.dp.toPx()
                drawRoundRect(
                    color = leaf.copy(alpha = 0.72f),
                    topLeft = Offset(step2, step2),
                    size = Size(w, h),
                    cornerRadius = corner,
                )
                drawRoundRect(
                    color = ink.copy(alpha = 0.10f),
                    topLeft = Offset(step2, step2),
                    size = Size(w, h),
                    cornerRadius = corner,
                    style = Stroke(width = 0.6.dp.toPx()),
                )
                drawRoundRect(
                    color = leaf.copy(alpha = 0.88f),
                    topLeft = Offset(step1, step1),
                    size = Size(w, h),
                    cornerRadius = corner,
                )
                drawRoundRect(
                    color = ink.copy(alpha = 0.12f),
                    topLeft = Offset(step1, step1),
                    size = Size(w, h),
                    cornerRadius = corner,
                    style = Stroke(width = 0.6.dp.toPx()),
                )
                // Top open leaf
                drawRoundRect(
                    color = leaf,
                    topLeft = Offset.Zero,
                    size = Size(w, h),
                    cornerRadius = corner,
                )
                // Laid-paper horizontal vergures & vertical chain lines (pontuseaux)
                val vergureStep = 3.5.dp.toPx()
                val vergureColor = ink.copy(alpha = 0.017f)
                var y = vergureStep
                while (y < h) {
                    drawLine(vergureColor, Offset(0f, y), Offset(w, y), strokeWidth = 0.6.dp.toPx())
                    y += vergureStep
                }
                val chainStep = 44.dp.toPx()
                val chainColor = ink.copy(alpha = 0.013f)
                var x = chainStep
                while (x < w) {
                    drawLine(chainColor, Offset(x, 0f), Offset(x, h), strokeWidth = 0.7.dp.toPx())
                    x += chainStep
                }
                // Subtle left book-gutter / spine shadow
                val spineW = 16.dp.toPx()
                drawRect(
                    brush = Brush.horizontalGradient(
                        colors = listOf(ink.copy(alpha = 0.055f), Color.Transparent),
                        startX = 0f,
                        endX = spineW,
                    ),
                    topLeft = Offset.Zero,
                    size = Size(spineW, h),
                )
                // Crisp printers' page border
                drawRoundRect(
                    color = ink.copy(alpha = 0.15f),
                    topLeft = Offset.Zero,
                    size = Size(w, h),
                    cornerRadius = corner,
                    style = Stroke(width = 0.75.dp.toPx()),
                )
            }
    ) {
        content()
    }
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
                if (tiles) {
                    Spacer(Modifier.height(10.dp))
                } else if (colors.paper) {
                    // Classic bookmaker's double-filet (Venetian rubric + fine sepia hairline)
                    Canvas(Modifier.fillMaxWidth().height(1.dp)) { drawRect(colors.accent.copy(alpha = 0.62f)) }
                    Spacer(Modifier.height(2.5.dp))
                    Canvas(Modifier.fillMaxWidth().height(0.6.dp)) { drawRect(colors.fg.copy(alpha = 0.18f)) }
                } else {
                    Rule(color = colors.fg)
                }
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
