package com.freedomfighter.readerspoems.data

import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

enum class ThemeMode {
    PAPER, DARK, LIGHT, SYSTEM,
    LAVANDE, SAUGE, NORDIQUE, TERRACOTTA, COQUETTE, MILITANTE, TORRIDE, NATURE
}

enum class FontChoice {
    SERIF, SANS, MONO;
    fun next(): FontChoice = entries[(ordinal + 1) % entries.size]
    companion object {
        fun parse(s: String?): FontChoice = runCatching { valueOf(s ?: "") }.getOrDefault(SERIF)
    }
}

enum class TextSize {
    SMALL, MEDIUM, LARGE;
    fun next(): TextSize = entries[(ordinal + 1) % entries.size]
    companion object {
        fun parse(s: String?): TextSize = runCatching { valueOf(s ?: "") }.getOrDefault(MEDIUM)
    }
}

enum class PoemLang(val code: String, val nativeName: String) {
    EN("en", "English"),
    FR("fr", "français"),
    DE("de", "Deutsch"),
    ES("es", "español"),
    PT("pt", "português"),
    RU("ru", "русский");

    companion object {
        fun fromCode(code: String?): PoemLang? =
            entries.firstOrNull { it.code.equals(code?.take(2), ignoreCase = true) }

        fun defaultForDevice(locale: Locale = Locale.getDefault()): PoemLang =
            fromCode(locale.language) ?: EN
    }
}

data class Settings(
    val selectedLangs: List<PoemLang> = listOf(PoemLang.defaultForDevice()),
    val activeLang: PoemLang = PoemLang.defaultForDevice(),
    val theme: ThemeMode = ThemeMode.PAPER,
    val font: FontChoice = FontChoice.SERIF,
    val textSize: TextSize = TextSize.MEDIUM,
) {
    fun selectedSummary(): String = selectedLangs.joinToString(" · ") { it.nativeName }
}

data class Poem(
    val day: Int,
    val month: Int,
    val dayOfMonth: Int,
    val title: String,
    val author: String,
    val year: Int?,
    val collection: String,
    val text: String,
    val prose: Boolean = false,
    /** True when the year is approximate ("c. 1650"): a range, an uncertain or a "not later than" date. */
    val yearCirca: Boolean = false,
    /** Language of the poem ("fr", "ru"…), read from its id; it picks the word for "about". */
    val lang: String = "",
) {
    fun colophon(): String {
        val col = collection.trim().takeUnless {
            it.isEmpty() || it.equals("null", ignoreCase = true) || it.equals("none", ignoreCase = true)
        } ?: ""
        val y = year?.takeIf { it > 0 }?.let { if (yearCirca) "${circaWord(lang)} $it" else it.toString() }
        return when {
            col.isNotEmpty() && y != null -> "$col, $y"
            col.isNotEmpty() -> col
            y != null -> y
            else -> ""
        }
    }
}

/** The abbreviation put before an approximate year, in the language of the poem. */
fun circaWord(lang: String): String = when (lang) {
    "fr" -> "v."
    "de" -> "um"
    "es" -> "h."
    "ru" -> "ок."
    else -> "c."
}

/**
 * Deterministic 365-day calendar mapping and past-days window:
 * - Every calendar date (month, day) maps to the same index 0..364 every year, leap year or not.
 * - Feb 29 maps to index 58 (Feb 28's slot) so March 1 is always index 59 and Dec 31 is always 364.
 * - Past days never expose any date after [today], and never reach back 365 days into an unread
 *   tomorrow from the previous year.
 */
object PoemCalendar {
    private val MONTH_OFFSETS = intArrayOf(
        0,   // Jan (31)
        31,  // Feb (28)
        59,  // Mar (31)
        90,  // Apr (30)
        120, // May (31)
        151, // Jun (30)
        181, // Jul (31)
        212, // Aug (31)
        243, // Sep (30)
        273, // Oct (31)
        304, // Nov (30)
        334, // Dec (31)
    )
    private val MONTH_LENGTHS = intArrayOf(31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

    fun dayIndexOf(date: LocalDate): Int {
        val m = (date.monthValue - 1).coerceIn(0, 11)
        val d = date.dayOfMonth.coerceIn(1, MONTH_LENGTHS[m])
        return (MONTH_OFFSETS[m] + (d - 1)).coerceIn(0, 364)
    }

    const val MAX_PAST_DAYS = 7

    /**
     * Today plus at most the 7 preceding days ([today] down to [today] - 7 days),
     * in reverse chronological order, without unveiling any future day or keeping older history.
     */
    fun pastDates(today: LocalDate): List<LocalDate> =
        (0L..MAX_PAST_DAYS.toLong()).map { today.minusDays(it) }

    fun formatDayMonth(date: LocalDate, locale: Locale = Locale.getDefault()): String {
        val lang = locale.language.lowercase(Locale.ROOT)
        if (lang == "fr" && date.dayOfMonth == 1) {
            val month = DateTimeFormatter.ofPattern("MMMM", Locale.FRENCH).format(date)
            return "1er $month"
        }
        val (pattern, loc) = when (lang) {
            "fr" -> "d MMMM" to Locale.FRENCH
            "de" -> "d. MMMM" to Locale.GERMAN
            "es" -> "d 'de' MMMM" to Locale.forLanguageTag("es")
            "pt" -> "d 'de' MMMM" to Locale.forLanguageTag("pt")
            "ru" -> "d MMMM" to Locale.forLanguageTag("ru")
            else -> "d MMMM" to Locale.ENGLISH
        }
        return DateTimeFormatter.ofPattern(pattern, loc).format(date)
    }
}
