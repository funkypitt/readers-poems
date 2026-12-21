package com.freedomfighter.readerspoems.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.freedomfighter.readerspoems.App
import com.freedomfighter.readerspoems.R
import com.freedomfighter.readerspoems.data.Palettes
import com.freedomfighter.readerspoems.data.PoemCalendar
import com.freedomfighter.readerspoems.data.PoemLang
import com.freedomfighter.readerspoems.data.PoemRepository
import com.freedomfighter.readerspoems.data.PoemShare
import java.time.LocalDate

private enum class Route { POEM, PREVIOUS_DAYS, LANGUAGES, SETTINGS }

@Composable
fun RootScreen(app: App, todayJumpRequests: Int) {
    val context = LocalContext.current
    val settings by app.prefs.settings.collectAsState()
    var today by remember { mutableStateOf(LocalDate.now()) }
    var selectedDate by remember { mutableStateOf(today) }
    var route by remember { mutableStateOf(Route.POEM) }
    var returnFromLanguagesTo by remember { mutableStateOf(Route.POEM) }
    var showMenu by remember { mutableStateOf(false) }
    var showThemeMenu by remember { mutableStateOf(false) }

    val lifecycleOwner = LocalLifecycleOwner.current
    DisposableEffect(lifecycleOwner) {
        val obs = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) {
                val now = LocalDate.now()
                if (now != today) {
                    today = now
                    selectedDate = now
                }
            }
        }
        lifecycleOwner.lifecycle.addObserver(obs)
        onDispose { lifecycleOwner.lifecycle.removeObserver(obs) }
    }

    LaunchedEffect(todayJumpRequests) {
        if (todayJumpRequests > 0) {
            val now = LocalDate.now()
            today = now
            selectedDate = now
            route = Route.POEM
        }
    }

    val pastDates = remember(today) { PoemCalendar.pastDates(today) }
    val earliestDate = pastDates.lastOrNull() ?: today
    if (selectedDate.isAfter(today)) selectedDate = today
    if (selectedDate.isBefore(earliestDate)) selectedDate = earliestDate

    ReaderTheme(settings) {
        when (route) {
            Route.POEM -> PoemScreen(
                date = selectedDate,
                today = today,
                earliestDate = earliestDate,
                hasPastDays = pastDates.size > 1,
                selectedLangs = settings.selectedLangs,
                activeLang = settings.activeLang,
                onSelectLang = { app.prefs.setActiveLang(it) },
                onBackToToday = { selectedDate = today },
                onOpenPreviousDays = { if (pastDates.size > 1) route = Route.PREVIOUS_DAYS },
                onStepDate = { next ->
                    if (!next.isAfter(today) && !next.isBefore(earliestDate)) {
                        selectedDate = next
                    }
                },
                onOpenMenu = { showMenu = true },
            )

            Route.PREVIOUS_DAYS -> PreviousDaysScreen(
                dates = pastDates,
                today = today,
                selectedLangs = settings.selectedLangs,
                activeLang = settings.activeLang,
                onSelectLang = { app.prefs.setActiveLang(it) },
                onPick = { picked ->
                    selectedDate = picked
                    route = Route.POEM
                },
                onBack = { route = Route.POEM },
            )

            Route.LANGUAGES -> LanguagesScreen(
                selectedLangs = settings.selectedLangs,
                onToggle = { app.prefs.togglePoemLang(it) },
                onBack = { route = returnFromLanguagesTo },
            )

            Route.SETTINGS -> SettingsScreen(
                app = app,
                onOpenLanguages = {
                    returnFromLanguagesTo = Route.SETTINGS
                    route = Route.LANGUAGES
                },
                onOpenThemeMenu = { showThemeMenu = true },
                onBack = { route = Route.POEM },
            )
        }

        if (showMenu) {
            val nextMode = Palettes.next(settings.theme)
            val nextThemeLabel = themeName(nextMode)
            val todayLabel = stringResource(R.string.today)
            val prevDaysLabel = stringResource(R.string.previous_days)
            val shareTextLabel = stringResource(R.string.share_text)
            val sharePdfLabel = stringResource(R.string.share_pdf)
            val langLabel = stringResource(R.string.poem_language)
            val coloursLabel = stringResource(R.string.colours)
            val settingsLabel = stringResource(R.string.settings)
            val currentPoem = PoemRepository.forDate(context, settings.activeLang, selectedDate)

            val items = buildList {
                if (selectedDate != today) {
                    add(MenuItem(todayLabel, PoemCalendar.formatDayMonth(today)) {
                        selectedDate = today
                        route = Route.POEM
                    })
                }
                if (currentPoem != null) {
                    add(MenuItem(shareTextLabel) {
                        PoemShare.shareText(context, currentPoem, shareTextLabel)
                    })
                    add(MenuItem(sharePdfLabel) {
                        PoemShare.sharePdf(context, currentPoem, settings.font, sharePdfLabel)
                    })
                }
                if (pastDates.size > 1) {
                    val yesterdayPoem = PoemRepository.forDate(context, settings.activeLang, today.minusDays(1))
                    add(MenuItem(prevDaysLabel, yesterdayPoem?.title) {
                        route = Route.PREVIOUS_DAYS
                    })
                }
                add(MenuItem(langLabel, settings.selectedSummary()) {
                    returnFromLanguagesTo = Route.POEM
                    route = Route.LANGUAGES
                })
            }

            val footer = listOf(
                MenuItem(nextThemeLabel, coloursLabel) {
                    app.prefs.setTheme(nextMode)
                },
                MenuItem(settingsLabel) {
                    route = Route.SETTINGS
                },
            )

            TextMenu(
                title = null,
                items = items,
                footer = footer,
                onDismiss = { showMenu = false },
            )
        }

        if (showThemeMenu) {
            val themeItems = Palettes.ALL.map { pal ->
                val label = themeName(pal.mode)
                MenuItem(label) { app.prefs.setTheme(pal.mode) }
            }
            TextMenu(
                title = stringResource(R.string.colours),
                items = themeItems,
                onDismiss = { showThemeMenu = false },
            )
        }
    }
}

/** Discreet inline switcher (e.g. `fr · en`) shown only when two or more languages are selected. */
@Composable
private fun InlineLanguageSwitch(
    langs: List<PoemLang>,
    active: PoemLang,
    onSelect: (PoemLang) -> Unit,
) {
    if (langs.size <= 1) return
    val colors = LocalColors.current
    val size = LocalTypo.current.title * 0.88f
    Row(verticalAlignment = Alignment.CenterVertically) {
        langs.forEachIndexed { idx, lg ->
            if (idx > 0) {
                T("·", Modifier.padding(horizontal = 4.dp), size = size, color = colors.dim)
            }
            T(
                text = lg.code,
                modifier = Modifier
                    .noRippleClickable { onSelect(lg) }
                    .padding(horizontal = 3.dp, vertical = 2.dp),
                size = size,
                color = if (lg == active) colors.fg else colors.dim,
            )
        }
    }
}

@Composable
private fun PoemScreen(
    date: LocalDate,
    today: LocalDate,
    earliestDate: LocalDate,
    hasPastDays: Boolean,
    selectedLangs: List<PoemLang>,
    activeLang: PoemLang,
    onSelectLang: (PoemLang) -> Unit,
    onBackToToday: () -> Unit,
    onOpenPreviousDays: () -> Unit,
    onStepDate: (LocalDate) -> Unit,
    onOpenMenu: () -> Unit,
) {
    val context = LocalContext.current
    val typo = LocalTypo.current
    val colors = LocalColors.current
    val poem = remember(activeLang, date) { PoemRepository.forDate(context, activeLang, date) }
    val scroll = rememberScrollState()
    val isPast = date != today

    if (isPast) {
        BackHandler(onBack = onBackToToday)
    }

    LaunchedEffect(date, activeLang) {
        scroll.scrollTo(0)
    }

    Page {
        Column(Modifier.fillMaxSize()) {
            ScreenTitle(
                title = PoemCalendar.formatDayMonth(date),
                onBack = if (isPast) onBackToToday else null,
                onTitle = if (!isPast && hasPastDays) onOpenPreviousDays else null,
                middle = if (selectedLangs.size > 1) {
                    { InlineLanguageSwitch(selectedLangs, activeLang, onSelectLang) }
                } else null,
                trailing = "⋯",
                onTrailing = onOpenMenu,
                drawRule = false,
            )

            Column(
                Modifier
                    .weight(1f)
                    .verticalScroll(scroll)
                    .padding(
                        start = rowPadH,
                        end = rowPadH,
                        top = 18.dp,
                        bottom = listBottom(36.dp),
                    )
            ) {
                if (poem != null) {
                    SelectionContainer {
                        Column(Modifier.fillMaxWidth()) {
                            T(
                                text = poem.title,
                                size = typo.poemTitle,
                                lineHeightMul = 1.24f,
                                poemFace = true,
                            )
                            Spacer(Modifier.height(6.dp))
                            T(
                                text = poem.author,
                                size = typo.title * 0.86f,
                                color = colors.dim,
                                poemFace = false,
                            )
                            Spacer(Modifier.height(28.dp))

                            val stanzas = remember(poem.text) { poem.text.split("\n\n") }
                            stanzas.forEachIndexed { sIdx, stanza ->
                                if (sIdx > 0) Spacer(Modifier.height(20.dp))
                                val lines = stanza.split("\n")
                                lines.forEachIndexed { lIdx, verse ->
                                    if (lIdx > 0) Spacer(Modifier.height(2.dp))
                                    VerseLine(verse)
                                }
                            }

                            val colophon = poem.colophon()
                            if (colophon.isNotBlank()) {
                                Spacer(Modifier.height(28.dp))
                                Small(colophon, color = colors.dim)
                            }
                        }
                    }
                }

                if (isPast) {
                    Spacer(Modifier.height(32.dp))
                    Rule()
                    val canGoOlder = date.isAfter(earliestDate)
                    val newer = date.plusDays(1)
                    val newerLabel = if (newer == today) stringResource(R.string.today) else stringResource(R.string.next_day)
                    Row(Modifier.fillMaxWidth()) {
                        if (canGoOlder) {
                            Box(Modifier.weight(1f)) {
                                Side(end = false) {
                                    TextRow(stringResource(R.string.previous_day), size = typo.title) {
                                        onStepDate(date.minusDays(1))
                                    }
                                }
                            }
                        }
                        Box(Modifier.weight(1f)) {
                            Side(start = !canGoOlder) {
                                TextRow(newerLabel, size = typo.title) {
                                    onStepDate(newer)
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun LanguagesScreen(
    selectedLangs: List<PoemLang>,
    onToggle: (PoemLang) -> Unit,
    onBack: () -> Unit,
) {
    BackHandler(onBack = onBack)
    Page {
        Column(Modifier.fillMaxSize()) {
            ScreenTitle(stringResource(R.string.poem_language), onBack = onBack)
            Column(
                Modifier
                    .weight(1f)
                    .verticalScroll(rememberScrollState())
                    .padding(bottom = listBottom())
            ) {
                PoemLang.entries.forEachIndexed { index, lg ->
                    if (index > 0) Rule()
                    val checked = lg in selectedLangs
                    val label = (if (checked) "✓  " else "    ") + lg.nativeName
                    TextRow(
                        text = label,
                        onClick = { onToggle(lg) },
                    )
                }
            }
        }
    }
}

@Composable
private fun PreviousDaysScreen(
    dates: List<LocalDate>,
    today: LocalDate,
    selectedLangs: List<PoemLang>,
    activeLang: PoemLang,
    onSelectLang: (PoemLang) -> Unit,
    onPick: (LocalDate) -> Unit,
    onBack: () -> Unit,
) {
    val context = LocalContext.current
    val todayWord = stringResource(R.string.today)
    val yesterdayWord = stringResource(R.string.yesterday)
    BackHandler(onBack = onBack)

    Page {
        Column(Modifier.fillMaxSize()) {
            ScreenTitle(
                title = stringResource(R.string.previous_days),
                onBack = onBack,
                middle = if (selectedLangs.size > 1) {
                    { InlineLanguageSwitch(selectedLangs, activeLang, onSelectLang) }
                } else null,
            )
            LazyColumn(
                Modifier.weight(1f),
                contentPadding = PaddingValues(bottom = listBottom()),
            ) {
                items(dates, key = { it.toString() }) { d ->
                    val p = remember(activeLang, d) { PoemRepository.forDate(context, activeLang, d) }
                    val dayText = when (d) {
                        today -> todayWord
                        today.minusDays(1) -> yesterdayWord
                        else -> PoemCalendar.formatDayMonth(d)
                    }
                    val sub = if (p != null) stringResource(R.string.pair, dayText, p.author) else dayText
                    TextRow(
                        text = p?.title ?: dayText,
                        secondary = sub,
                        onClick = { onPick(d) },
                    )
                }
            }
        }
    }
}

@Composable
private fun SettingsScreen(
    app: App,
    onOpenLanguages: () -> Unit,
    onOpenThemeMenu: () -> Unit,
    onBack: () -> Unit,
) {
    val settings by app.prefs.settings.collectAsState()
    BackHandler(onBack = onBack)

    Page {
        Column(Modifier.fillMaxSize()) {
            ScreenTitle(stringResource(R.string.settings), onBack = onBack)
            Column(
                Modifier
                    .weight(1f)
                    .verticalScroll(rememberScrollState())
                    .padding(bottom = listBottom())
            ) {
                TextRow(
                    text = settings.selectedSummary(),
                    secondary = stringResource(R.string.poem_language),
                    onClick = onOpenLanguages,
                )
                Rule()
                TextRow(
                    text = themeName(settings.theme),
                    secondary = stringResource(R.string.colours),
                    onClick = onOpenThemeMenu,
                )
                Rule()
                TextRow(
                    text = fontName(settings.font),
                    secondary = stringResource(R.string.font),
                    onClick = { app.prefs.setFont(settings.font.next()) },
                )
                Rule()
                TextRow(
                    text = sizeName(settings.textSize),
                    secondary = stringResource(R.string.text_size),
                    onClick = { app.prefs.setTextSize(settings.textSize.next()) },
                )
                Rule()
                Small(
                    text = stringResource(R.string.about_line),
                    modifier = Modifier.padding(horizontal = rowPadH, vertical = 20.dp),
                    maxLines = 4,
                )
            }
        }
    }
}
