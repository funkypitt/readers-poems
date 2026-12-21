package com.freedomfighter.readerspoems.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Color
import android.widget.RemoteViews
import com.freedomfighter.readerspoems.DayTickReceiver
import com.freedomfighter.readerspoems.MainActivity
import com.freedomfighter.readerspoems.R
import com.freedomfighter.readerspoems.data.Palettes
import com.freedomfighter.readerspoems.data.PoemRepository
import com.freedomfighter.readerspoems.data.Prefs
import java.time.LocalDate

/**
 * Standard Android home-screen widget: today's poem title over its author, in the app's
 * chosen colour theme. Tapping opens Reader's Poems directly on today's poem.
 */
object PoemWidget {
    const val EXTRA_TODAY = "com.freedomfighter.readerspoems.EXTRA_TODAY"

    fun colors(context: Context): Triple<Int, Int, Int> {
        val theme = Prefs.currentTheme(context)
        val systemDark = (context.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES
        val p = Palettes.of(theme, systemDark)
        val fg = p.fg.toInt()
        return Triple(p.bg.toInt(), fg, Color.argb(145, Color.red(fg), Color.green(fg), Color.blue(fg)))
    }

    fun render(context: Context, mgr: AppWidgetManager, ids: IntArray) {
        val lang = Prefs.currentPoemLang(context)
        val poem = PoemRepository.forDate(context, lang, LocalDate.now())
        val (bg, fg, dim) = colors(context)
        val flags = PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        val open = Intent(context, MainActivity::class.java)
            .setAction(Intent.ACTION_MAIN)
            .putExtra(EXTRA_TODAY, true)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        val pi = PendingIntent.getActivity(context, 1, open, flags)

        ids.forEach { id ->
            val v = RemoteViews(context.packageName, R.layout.widget_line)
            v.setInt(R.id.widget_root, "setBackgroundColor", bg)
            v.setTextColor(R.id.widget_title, fg)
            v.setTextColor(R.id.widget_sub, dim)
            v.setTextViewText(R.id.widget_title, poem?.title ?: context.getString(R.string.app_name))
            v.setTextViewText(R.id.widget_sub, poem?.author ?: context.getString(R.string.widget_name))
            v.setOnClickPendingIntent(R.id.widget_root, pi)
            mgr.updateAppWidget(id, v)
        }
    }

    fun refresh(context: Context) {
        val ctx = context.applicationContext
        val mgr = AppWidgetManager.getInstance(ctx) ?: return
        val ids = mgr.getAppWidgetIds(ComponentName(ctx, PoemWidgetProvider::class.java))
        if (ids.isNotEmpty()) render(ctx, mgr, ids)
    }
}

class PoemWidgetProvider : AppWidgetProvider() {
    override fun onUpdate(context: Context, mgr: AppWidgetManager, ids: IntArray) {
        PoemWidget.render(context, mgr, ids)
        DayTickReceiver.scheduleNextDay(context)
    }
}
