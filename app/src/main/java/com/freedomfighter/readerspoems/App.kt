package com.freedomfighter.readerspoems

import android.app.Application
import com.freedomfighter.readerspoems.data.Prefs
import com.freedomfighter.readerspoems.widget.PoemWidget

class App : Application() {
    val prefs: Prefs by lazy {
        Prefs(this) {
            PoemWidget.refresh(this)
            PoemProvider.notifyChanged(this)
        }
    }

    override fun onCreate() {
        super.onCreate()
        DayTickReceiver.scheduleNextDay(this)
    }
}
