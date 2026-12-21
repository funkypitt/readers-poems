package com.freedomfighter.readerspoems

import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.database.Cursor
import android.database.MatrixCursor
import android.net.Uri
import android.os.Binder
import com.freedomfighter.readerspoems.data.PoemRepository
import com.freedomfighter.readerspoems.data.Prefs
import com.freedomfighter.readerspoems.widget.PoemWidget
import java.time.LocalDate

/**
 * Read-only provider (`content://com.freedomfighter.readerspoems/today`) serving today's
 * public-domain poem (title, author, year, collection, language, text, and theme colours)
 * to Reader's Launcher's built-in PoemTile.
 */
class PoemProvider : ContentProvider() {
    companion object {
        const val AUTHORITY = "com.freedomfighter.readerspoems"
        val TODAY: Uri = Uri.parse("content://$AUTHORITY/today")

        fun notifyChanged(context: Context) {
            runCatching { context.contentResolver.notifyChange(TODAY, null) }
        }
    }

    override fun onCreate(): Boolean = true

    override fun query(
        uri: Uri,
        projection: Array<String>?,
        selection: String?,
        selectionArgs: Array<String>?,
        sortOrder: String?
    ): Cursor? {
        val ctx = context ?: return null
        val cursor = MatrixCursor(
            arrayOf("day", "title", "author", "year", "collection", "language", "text", "bg", "fg")
        )
        val token = Binder.clearCallingIdentity()
        try {
            val lang = Prefs.currentPoemLang(ctx)
            val poem = PoemRepository.forDate(ctx, lang, LocalDate.now())
            val (bg, fg, _) = PoemWidget.colors(ctx)
            if (poem != null) {
                cursor.addRow(
                    arrayOf<Any?>(
                        poem.day,
                        poem.title,
                        poem.author,
                        poem.year ?: 0,
                        poem.collection,
                        lang.code,
                        poem.text,
                        bg,
                        fg,
                    )
                )
            }
        } finally {
            Binder.restoreCallingIdentity(token)
        }
        cursor.setNotificationUri(ctx.contentResolver, TODAY)
        return cursor
    }

    override fun getType(uri: Uri): String? = null
    override fun insert(uri: Uri, values: ContentValues?): Uri? = null
    override fun delete(uri: Uri, selection: String?, selectionArgs: Array<String>?): Int = 0
    override fun update(uri: Uri, values: ContentValues?, selection: String?, selectionArgs: Array<String>?): Int = 0
}
