package com.freedomfighter.readerspoems.data

import android.content.ClipData
import android.content.Context
import android.content.Intent
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Typeface
import android.graphics.pdf.PdfDocument
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import androidx.core.content.FileProvider
import androidx.core.content.res.ResourcesCompat
import com.freedomfighter.readerspoems.R
import java.io.File
import java.io.OutputStream
import java.text.Normalizer

/**
 * Plain-text and letterpress-clean A4 PDF sharing for any poem.
 * PDF files follow the Reader's family naming convention: `readers-poems-<author>-<title>.pdf`.
 */
object PoemShare {
    private const val PAGE_W = 595
    private const val PAGE_H = 842
    private const val SIDE = 72f
    private const val TOP = 76f
    private const val BOTTOM = 72f
    private const val TITLE_SIZE = 19f
    private const val AUTHOR_SIZE = 11.5f
    private const val VERSE_SIZE = 11.5f
    private const val COLOPHON_SIZE = 9.5f
    private const val LINE_MULT = 1.48f
    private const val STANZA_GAP = 14f

    fun formatPlainText(poem: Poem): String = buildString {
        append(poem.title)
        append('\n')
        append(poem.author)
        append("\n\n")
        append(poem.text)
        val col = poem.colophon()
        if (col.isNotBlank()) {
            append("\n\n")
            append(col)
        }
    }

    fun pdfFileName(poem: Poem): String {
        val raw = "${poem.author}-${poem.title}"
        val decomposed = Normalizer.normalize(raw, Normalizer.Form.NFD)
            .replace(Regex("\\p{InCombiningDiacriticalMarks}+"), "")
        val slug = decomposed
            .lowercase()
            .replace(Regex("[^\\p{L}\\p{N}]+"), "-")
            .trim('-')
            .take(56)
            .trim('-')
            .ifBlank { "poem-${poem.day}" }
        return "readers-poems-$slug.pdf"
    }

    fun shareText(context: Context, poem: Poem, chooserTitle: String) {
        val send = Intent(Intent.ACTION_SEND)
            .setType("text/plain")
            .putExtra(Intent.EXTRA_SUBJECT, "${poem.title} — ${poem.author}")
            .putExtra(Intent.EXTRA_TEXT, formatPlainText(poem))
        context.startActivity(Intent.createChooser(send, chooserTitle))
    }

    fun writePdfToCache(context: Context, poem: Poem, fontChoice: FontChoice): File {
        val dir = File(context.cacheDir, "exports")
        dir.listFiles()?.forEach { it.delete() }
        dir.mkdirs()
        val file = File(dir, pdfFileName(poem))
        file.outputStream().use { renderPdf(context, poem, fontChoice, it) }
        return file
    }

    fun sharePdf(context: Context, poem: Poem, fontChoice: FontChoice, chooserTitle: String) {
        val file = runCatching { writePdfToCache(context, poem, fontChoice) }.getOrNull() ?: return
        val uri = FileProvider.getUriForFile(context, "${context.packageName}.exports", file)
        val send = Intent(Intent.ACTION_SEND)
            .setType("application/pdf")
            .putExtra(Intent.EXTRA_STREAM, uri)
            .putExtra(Intent.EXTRA_SUBJECT, "${poem.title} — ${poem.author}")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        send.clipData = ClipData.newRawUri(file.name, uri)
        context.startActivity(
            Intent.createChooser(send, chooserTitle)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        )
    }

    private fun resolveFaces(context: Context, fontChoice: FontChoice): Pair<Typeface, Typeface> {
        val poemFace = when (fontChoice) {
            FontChoice.SERIF -> runCatching { ResourcesCompat.getFont(context, R.font.literata_regular) }.getOrNull() ?: Typeface.SERIF
            FontChoice.SANS -> runCatching { ResourcesCompat.getFont(context, R.font.roboto_light) }.getOrNull() ?: Typeface.SANS_SERIF
            FontChoice.MONO -> runCatching { ResourcesCompat.getFont(context, R.font.roboto_mono_regular) }.getOrNull() ?: Typeface.MONOSPACE
        }
        val uiFace = runCatching { ResourcesCompat.getFont(context, R.font.roboto_light) }.getOrNull() ?: Typeface.SANS_SERIF
        return poemFace to uiFace
    }

    fun renderPdf(context: Context, poem: Poem, fontChoice: FontChoice, out: OutputStream): Int {
        val total = layoutPages(null, context, poem, fontChoice, 0)
        val pdf = PdfDocument()
        try {
            layoutPages(pdf, context, poem, fontChoice, total)
            pdf.writeTo(out)
        } finally {
            pdf.close()
        }
        return total
    }

    private fun layoutPages(
        pdf: PdfDocument?,
        context: Context,
        poem: Poem,
        fontChoice: FontChoice,
        totalPages: Int,
    ): Int {
        val (poemFace, uiFace) = resolveFaces(context, fontChoice)
        val contentWidth = (PAGE_W - 2 * SIDE).toInt()
        val limitY = PAGE_H - BOTTOM

        val titlePaint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.BLACK
            textSize = TITLE_SIZE
            typeface = poemFace
        }
        val authorPaint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.rgb(0x60, 0x60, 0x60)
            textSize = AUTHOR_SIZE
            typeface = uiFace
        }
        val versePaint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.BLACK
            textSize = VERSE_SIZE
            typeface = poemFace
        }
        val colophonPaint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.rgb(0x75, 0x75, 0x75)
            textSize = COLOPHON_SIZE
            typeface = uiFace
        }
        val footerPaint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.rgb(0x88, 0x88, 0x88)
            textSize = 9f
            typeface = uiFace
            textAlign = Paint.Align.CENTER
        }

        fun makeLayout(text: String, paint: TextPaint, mult: Float = LINE_MULT): StaticLayout =
            StaticLayout.Builder.obtain(text, 0, text.length, paint, contentWidth)
                .setAlignment(Layout.Alignment.ALIGN_NORMAL)
                .setLineSpacing(0f, mult)
                .setIncludePad(false)
                .build()

        var pageNum = 0
        var page: PdfDocument.Page? = null
        var canvas: Canvas? = null
        var y = TOP

        fun finishCurrentPage() {
            val c = canvas
            if (c != null && totalPages > 1) {
                c.drawText("$pageNum / $totalPages", PAGE_W / 2f, PAGE_H - 36f, footerPaint)
            }
            page?.let { pdf?.finishPage(it) }
            page = null
            canvas = null
        }

        fun startNewPage() {
            finishCurrentPage()
            pageNum++
            page = pdf?.startPage(PdfDocument.PageInfo.Builder(PAGE_W, PAGE_H, pageNum).create())
            canvas = page?.canvas?.also { it.drawColor(Color.WHITE) }
            y = TOP
        }

        fun drawBlock(layout: StaticLayout) {
            val h = layout.height.toFloat()
            if (y + h <= limitY || (y == TOP && layout.lineCount <= 1)) {
                canvas?.let { c ->
                    c.save()
                    c.translate(SIDE, y)
                    layout.draw(c)
                    c.restore()
                }
                y += h
                return
            }
            // If an entire short stanza fits on a fresh page, move it cleanly without splitting
            val roomOnFreshPage = limitY - TOP
            if (h <= roomOnFreshPage * 0.45f && y > TOP) {
                startNewPage()
                canvas?.let { c ->
                    c.save()
                    c.translate(SIDE, y)
                    layout.draw(c)
                    c.restore()
                }
                y += h
                return
            }
            // Otherwise flow line by line across page boundary
            var firstLine = 0
            while (firstLine < layout.lineCount) {
                val topOffset = layout.getLineTop(firstLine).toFloat()
                var endLine = firstLine
                while (endLine < layout.lineCount && y + (layout.getLineBottom(endLine) - topOffset) <= limitY) {
                    endLine++
                }
                if (endLine == firstLine) {
                    if (y > TOP) {
                        startNewPage()
                        continue
                    } else {
                        endLine = firstLine + 1
                    }
                }
                val sliceHeight = layout.getLineBottom(endLine - 1) - topOffset
                canvas?.let { c ->
                    c.save()
                    c.clipRect(SIDE, y, SIDE + contentWidth, y + sliceHeight)
                    c.translate(SIDE, y - topOffset)
                    layout.draw(c)
                    c.restore()
                }
                y += sliceHeight
                firstLine = endLine
                if (firstLine < layout.lineCount) {
                    startNewPage()
                }
            }
        }

        startNewPage()
        drawBlock(makeLayout(poem.title, titlePaint, 1.22f))
        y += 6f
        drawBlock(makeLayout(poem.author, authorPaint, 1.25f))
        y += 24f

        val stanzas = poem.text.split("\n\n")
        stanzas.forEachIndexed { idx, stanza ->
            if (idx > 0) y += STANZA_GAP
            val body = if (poem.prose) stanza.replace('\n', ' ').trim() else stanza
            drawBlock(makeLayout(body, versePaint, LINE_MULT))
        }

        val col = poem.colophon()
        if (col.isNotBlank()) {
            y += 22f
            if (y + 18f > limitY) startNewPage()
            drawBlock(makeLayout(col, colophonPaint, 1.25f))
        }

        finishCurrentPage()
        return pageNum
    }
}
