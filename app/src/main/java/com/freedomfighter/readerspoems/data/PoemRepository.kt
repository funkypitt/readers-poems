package com.freedomfighter.readerspoems.data

import android.content.Context
import org.json.JSONArray
import java.time.LocalDate
import java.util.concurrent.ConcurrentHashMap

/**
 * Loads and caches the 365 bundled public-domain poems for each of the six Reader's languages
 * from `assets/poems/poems_<lang>.json`. Safe to call from Activity, AppWidgetProvider, or
 * ContentProvider (even before Application.onCreate completes).
 */
object PoemRepository {
    private val cache = ConcurrentHashMap<PoemLang, List<Poem>>()

    fun all(context: Context, lang: PoemLang): List<Poem> {
        cache[lang]?.let { return it }
        val loaded = parseJson(
            context.assets.open("poems/poems_${lang.code}.json")
                .bufferedReader(Charsets.UTF_8)
                .use { it.readText() }
        )
        cache[lang] = loaded
        return loaded
    }

    fun forDate(context: Context, lang: PoemLang, date: LocalDate = LocalDate.now()): Poem? {
        val list = runCatching { all(context, lang) }.getOrNull() ?: return null
        if (list.isEmpty()) return null
        val index = PoemCalendar.dayIndexOf(date)
        return list[index % list.size]
    }

    internal fun parseJson(raw: String): List<Poem> {
        val arr = JSONArray(raw)
        val out = ArrayList<Poem>(arr.length())
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            out.add(
                Poem(
                    day = o.optInt("day", i + 1),
                    month = o.optInt("month", 1),
                    dayOfMonth = o.optInt("dayOfMonth", 1),
                    title = o.getString("title"),
                    author = o.getString("author"),
                    year = if (o.isNull("year")) null else o.optInt("year").takeIf { it > 0 },
                    collection = if (o.isNull("collection")) "" else o.optString("collection", "").trim(),
                    text = o.getString("text"),
                    prose = o.optBoolean("prose", false),
                    yearCirca = o.optBoolean("yearCirca", false),
                    lang = o.optString("id", "").substringBefore('-', ""),
                )
            )
        }
        return out
    }
}
