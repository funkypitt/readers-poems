package com.freedomfighter.readerspoems

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import com.freedomfighter.readerspoems.widget.PoemWidget
import java.time.LocalDate
import java.time.ZoneId

/**
 * Redraws the standard Android widget and notifies Reader's Launcher's PoemTile right after
 * midnight (00:01 local time), on reboot, and whenever the clock, timezone, or locale changes.
 */
class DayTickReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        PoemWidget.refresh(context)
        PoemProvider.notifyChanged(context)
        scheduleNextDay(context)
    }

    companion object {
        private const val ACTION_NEW_DAY = "com.freedomfighter.readerspoems.NEW_DAY"
        private const val REQUEST_CODE = 11

        fun scheduleNextDay(context: Context) {
            val mgr = context.getSystemService(Context.ALARM_SERVICE) as? AlarmManager ?: return
            val triggerAt = LocalDate.now()
                .plusDays(1)
                .atTime(0, 1)
                .atZone(ZoneId.systemDefault())
                .toInstant()
                .toEpochMilli()
            val intent = Intent(context, DayTickReceiver::class.java).setAction(ACTION_NEW_DAY)
            val pi = PendingIntent.getBroadcast(
                context,
                REQUEST_CODE,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            // Non-exact set() needs no special permission and wakes within the first window after midnight
            runCatching { mgr.set(AlarmManager.RTC, triggerAt, pi) }
        }
    }
}
