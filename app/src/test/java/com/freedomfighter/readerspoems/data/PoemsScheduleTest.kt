package com.freedomfighter.readerspoems.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.util.Locale

class PoemsScheduleTest {

    @Test
    fun normalYearCoversAll365IndicesInExactOrder() {
        var d = LocalDate.of(2026, 1, 1)
        for (expected in 0 until 365) {
            assertEquals("Date $d", expected, PoemCalendar.dayIndexOf(d))
            d = d.plusDays(1)
        }
    }

    @Test
    fun leapYearKeepsFixedCalendarDatesAligned() {
        assertEquals(0, PoemCalendar.dayIndexOf(LocalDate.of(2028, 1, 1)))
        assertEquals(58, PoemCalendar.dayIndexOf(LocalDate.of(2028, 2, 28)))
        assertEquals(58, PoemCalendar.dayIndexOf(LocalDate.of(2028, 2, 29)))
        assertEquals(59, PoemCalendar.dayIndexOf(LocalDate.of(2028, 3, 1)))
        assertEquals(354, PoemCalendar.dayIndexOf(LocalDate.of(2028, 12, 21)))
        assertEquals(364, PoemCalendar.dayIndexOf(LocalDate.of(2028, 12, 31)))
    }

    @Test
    fun pastDatesAreStrictlyLimitedToSevenPastDaysAndNeverFuture() {
        val today = LocalDate.of(2026, 12, 21)
        val dates = PoemCalendar.pastDates(today = today)
        assertEquals(8, dates.size) // today + 7 past days
        assertEquals(today, dates.first())
        assertEquals(LocalDate.of(2026, 12, 14), dates.last())
        assertFalse(dates.contains(LocalDate.of(2026, 12, 13)))
        assertFalse(dates.contains(LocalDate.of(2026, 12, 22)))
    }

    @Test
    fun pastDatesCrossNewYearWithSameSevenDayLimit() {
        val jan2 = LocalDate.of(2027, 1, 2)
        val dates = PoemCalendar.pastDates(today = jan2)
        assertEquals(8, dates.size)
        assertEquals(jan2, dates.first())
        assertEquals(LocalDate.of(2026, 12, 26), dates.last())
        assertFalse(dates.contains(LocalDate.of(2027, 1, 3)))
    }

    @Test
    fun dateFormattingIsIdiomaticInAllSixLanguages() {
        val dec21 = LocalDate.of(2026, 12, 21)
        val jan1 = LocalDate.of(2026, 1, 1)
        assertEquals("1er janvier", PoemCalendar.formatDayMonth(jan1, Locale.FRENCH))
        assertEquals("21 décembre", PoemCalendar.formatDayMonth(dec21, Locale.FRENCH))
        assertEquals("21 December", PoemCalendar.formatDayMonth(dec21, Locale.ENGLISH))
        assertEquals("21. Dezember", PoemCalendar.formatDayMonth(dec21, Locale.GERMAN))
        assertTrue(PoemCalendar.formatDayMonth(dec21, Locale.forLanguageTag("es")).contains("21 de "))
        assertTrue(PoemCalendar.formatDayMonth(dec21, Locale.forLanguageTag("pt")).contains("21 de "))
        assertTrue(PoemCalendar.formatDayMonth(dec21, Locale.forLanguageTag("ru")).startsWith("21 "))
    }

    @Test
    fun multiLanguageSelectionPreservesCanonicalOrderAndActiveLanguage() {
        val (langs1, active1) = Prefs.parseSelectedLangs("ru,fr,en", "fr", PoemLang.EN)
        assertEquals(listOf(PoemLang.EN, PoemLang.FR, PoemLang.RU), langs1)
        assertEquals(PoemLang.FR, active1)

        val (langs2, active2) = Prefs.parseSelectedLangs(null, null, PoemLang.DE)
        assertEquals(listOf(PoemLang.DE), langs2)
        assertEquals(PoemLang.DE, active2)
    }

    @Test
    fun paperIsDefaultThemeAndColophonStripsPlaceholders() {
        assertEquals(ThemeMode.PAPER, Settings().theme)
        assertEquals(ThemeMode.PAPER, Palettes.parse(null))
        assertEquals(ThemeMode.DARK, Palettes.next(ThemeMode.PAPER))
        assertTrue(Palettes.of(ThemeMode.PAPER, systemDark = false).paper)
        assertFalse(Palettes.of(ThemeMode.PAPER, systemDark = false).tiles)

        val p1 = Poem(1, 1, 1, "T", "A", 1857, "None", "text")
        assertEquals("1857", p1.colophon())
        val p2 = Poem(1, 1, 1, "T", "A", null, "null", "text")
        assertEquals("", p2.colophon())
        val p3 = Poem(1, 1, 1, "T", "A", 1857, "Les Fleurs du mal", "text")
        assertEquals("Les Fleurs du mal, 1857", p3.colophon())
    }
}
