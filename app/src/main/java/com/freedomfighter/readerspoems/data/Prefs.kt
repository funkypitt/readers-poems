package com.freedomfighter.readerspoems.data

import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

class Prefs(context: Context, private val onChange: () -> Unit = {}) {
    private val sp = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)

    private val _settings = MutableStateFlow(readSettings(context))
    val settings: StateFlow<Settings> = _settings

    fun setActiveLang(lang: PoemLang) {
        val cur = _settings.value
        val nextList = if (lang in cur.selectedLangs) cur.selectedLangs else cur.selectedLangs + lang
        saveLangs(nextList, lang)
    }

    fun togglePoemLang(lang: PoemLang) {
        val cur = _settings.value
        val currentList = cur.selectedLangs
        val nextList = if (lang in currentList) {
            if (currentList.size <= 1) return // Always keep at least one selected language
            currentList.filter { it != lang }
        } else {
            // Preserve canonical enum order (EN, FR, DE, ES, PT, RU) for stable switcher display
            PoemLang.entries.filter { it in currentList || it == lang }
        }
        val nextActive = when {
            lang !in currentList -> lang // Just enabled: make it active right away
            cur.activeLang in nextList -> cur.activeLang
            else -> nextList.first()
        }
        saveLangs(nextList, nextActive)
    }

    private fun saveLangs(list: List<PoemLang>, active: PoemLang) {
        sp.edit()
            .putString(KEY_LANGS, list.joinToString(",") { it.code })
            .putString(KEY_LANG, active.code)
            .apply()
        _settings.value = _settings.value.copy(selectedLangs = list, activeLang = active)
        onChange()
    }

    fun setTheme(theme: ThemeMode) {
        sp.edit().putString(KEY_THEME, theme.name).apply()
        _settings.value = _settings.value.copy(theme = theme)
        onChange()
    }

    fun setFont(font: FontChoice) {
        sp.edit().putString(KEY_FONT, font.name).apply()
        _settings.value = _settings.value.copy(font = font)
        onChange()
    }

    fun setTextSize(size: TextSize) {
        sp.edit().putString(KEY_SIZE, size.name).apply()
        _settings.value = _settings.value.copy(textSize = size)
        onChange()
    }

    companion object {
        const val FILE = "settings"
        const val KEY_LANG = "poem_lang"
        const val KEY_LANGS = "poem_langs"
        const val KEY_THEME = "theme"
        const val KEY_FONT = "font"
        const val KEY_SIZE = "text_size"

        fun parseSelectedLangs(rawList: String?, rawActive: String?, fallback: PoemLang = PoemLang.defaultForDevice()): Pair<List<PoemLang>, PoemLang> {
            val parsed = rawList
                ?.split(",")
                ?.mapNotNull { PoemLang.fromCode(it.trim()) }
                ?.distinct()
                .orEmpty()
            val single = PoemLang.fromCode(rawActive)
            val list = when {
                parsed.isNotEmpty() -> PoemLang.entries.filter { it in parsed }
                single != null -> listOf(single)
                else -> listOf(fallback)
            }
            val active = if (single != null && single in list) single else list.first()
            return list to active
        }

        fun currentPoemLang(context: Context): PoemLang {
            val sp = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)
            return parseSelectedLangs(
                sp.getString(KEY_LANGS, null),
                sp.getString(KEY_LANG, null),
            ).second
        }

        fun currentTheme(context: Context): ThemeMode {
            val sp = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)
            return Palettes.parse(sp.getString(KEY_THEME, null))
        }

        private fun readSettings(context: Context): Settings {
            val sp = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)
            val (langs, active) = parseSelectedLangs(
                sp.getString(KEY_LANGS, null),
                sp.getString(KEY_LANG, null),
            )
            return Settings(
                selectedLangs = langs,
                activeLang = active,
                theme = Palettes.parse(sp.getString(KEY_THEME, null)),
                font = FontChoice.parse(sp.getString(KEY_FONT, null)),
                textSize = TextSize.parse(sp.getString(KEY_SIZE, null)),
            )
        }
    }
}
