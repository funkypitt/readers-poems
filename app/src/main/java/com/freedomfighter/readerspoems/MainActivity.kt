package com.freedomfighter.readerspoems

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.setValue
import com.freedomfighter.readerspoems.ui.RootScreen
import com.freedomfighter.readerspoems.widget.PoemWidget

class MainActivity : ComponentActivity() {
    private var todayJumpRequests by mutableIntStateOf(0)

    override fun onCreate(savedInstanceState: Bundle?) {
        enableEdgeToEdge()
        super.onCreate(savedInstanceState)
        if (intent?.getBooleanExtra(PoemWidget.EXTRA_TODAY, false) == true) {
            todayJumpRequests++
        }
        val app = application as App
        setContent {
            RootScreen(app = app, todayJumpRequests = todayJumpRequests)
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        if (intent.getBooleanExtra(PoemWidget.EXTRA_TODAY, false)) {
            todayJumpRequests++
        }
    }

    override fun onPause() {
        super.onPause()
        PoemWidget.refresh(this)
        PoemProvider.notifyChanged(this)
    }
}
