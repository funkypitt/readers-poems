import SwiftUI
import UIKit

private let rowPadH: CGFloat = 28
private let rowPadV: CGFloat = 14
private let tileGap: CGFloat = 12
private let tileCorner: CGFloat = 18

private func uiFont(size: CGFloat) -> Font {
    Font.custom("Roboto-Light", size: size)
}

private func poemUiFont(choice: FontChoice, size: CGFloat) -> UIFont {
    let name: String
    switch choice {
    case .serif: name = "Literata-Regular"
    case .sans: name = "Roboto-Light"
    case .mono: name = "RobotoMono-Regular"
    }
    return UIFont(name: name, size: size) ?? UIFont.systemFont(ofSize: size)
}

private func poemFont(choice: FontChoice, size: CGFloat) -> Font {
    switch choice {
    case .serif: return Font.custom("Literata-Regular", size: size)
    case .sans: return Font.custom("Roboto-Light", size: size)
    case .mono: return Font.custom("RobotoMono-Regular", size: size)
    }
}

struct PaperLeafBackground: View {
    let palette: Palette

    var body: some View {
        Canvas { ctx, size in
            let w = size.width
            let h = size.height
            let corner = CGSize(width: 2.5, height: 2.5)
            // Stacked leaves along right fore-edge and bottom edge
            for (off, fillAlpha, strokeAlpha) in [(4.2, 0.72, 0.10), (2.2, 0.88, 0.12)] {
                let r = CGRect(x: off, y: off, width: w - off, height: h - off)
                let path = Path(roundedRect: r, cornerSize: corner)
                ctx.fill(path, with: .color(palette.bg.opacity(fillAlpha)))
                ctx.stroke(path, with: .color(palette.fg.opacity(strokeAlpha)), lineWidth: 0.6)
            }
            let mainRect = CGRect(x: 0, y: 0, width: w - 4.5, height: h - 4.5)
            let mainPath = Path(roundedRect: mainRect, cornerSize: corner)
            ctx.fill(mainPath, with: .color(palette.bg))

            // Laid-paper vergures & vertical chain lines
            var y: CGFloat = 3.5
            while y < mainRect.height {
                var ln = Path()
                ln.move(to: CGPoint(x: 0, y: y))
                ln.addLine(to: CGPoint(x: mainRect.width, y: y))
                ctx.stroke(ln, with: .color(palette.fg.opacity(0.017)), lineWidth: 0.6)
                y += 3.5
            }
            var x: CGFloat = 44
            while x < mainRect.width {
                var ln = Path()
                ln.move(to: CGPoint(x: x, y: 0))
                ln.addLine(to: CGPoint(x: x, y: mainRect.height))
                ctx.stroke(ln, with: .color(palette.fg.opacity(0.013)), lineWidth: 0.7)
                x += 44
            }
            // Left spine/gutter shadow
            let spineRect = CGRect(x: 0, y: 0, width: 16, height: mainRect.height)
            ctx.fill(
                Path(spineRect),
                with: .linearGradient(
                    Gradient(colors: [palette.fg.opacity(0.055), .clear]),
                    startPoint: .zero,
                    endPoint: CGPoint(x: 16, y: 0)
                )
            )
            ctx.stroke(mainPath, with: .color(palette.fg.opacity(0.15)), lineWidth: 0.75)
        }
    }
}

struct DiscreetThemeButtonView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        let ink = app.palette.dim.opacity(0.72)
        Button(action: { app.showThemeMenu = true }) {
            Canvas { ctx, size in
                let d = min(size.width, size.height)
                let r = d / 2.0 - 0.6
                let c = CGPoint(x: size.width / 2.0, y: size.height / 2.0)
                let circleRect = CGRect(x: c.x - r, y: c.y - r, width: r * 2, height: r * 2)
                ctx.stroke(Path(ellipseIn: circleRect), with: .color(ink), lineWidth: 1.05)
                var half = Path()
                half.move(to: c)
                half.addArc(center: c, radius: r, startAngle: .degrees(90), endAngle: .degrees(270), clockwise: false)
                half.closeSubpath()
                ctx.fill(half, with: .color(ink))
            }
            .frame(width: 13.5, height: 13.5)
            .padding(.leading, 8)
            .padding(.trailing, 2)
            .padding(.vertical, 6)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(L("change_theme"))
    }
}

struct RootView: View {
    @EnvironmentObject var app: AppState
    @Environment(\.scenePhase) private var scenePhase

    var body: some View {
        ZStack {
            (app.palette.paper ? app.palette.surround : app.palette.bg)
                .ignoresSafeArea()

            Group {
                switch app.route {
                case .poem:
                    PoemScreenView()
                case .previousDays:
                    PreviousDaysView()
                case .languages:
                    LanguagesScreenView()
                case .settings:
                    SettingsScreenView()
                }
            }
            .frame(maxWidth: 680)
            .background(
                Group {
                    if app.palette.paper {
                        PaperLeafBackground(palette: app.palette)
                    }
                }
            )
            .padding(.horizontal, app.palette.paper ? 7 : 0)
            .padding(.vertical, app.palette.paper ? 4 : 0)

            if app.showMenu {
                MainMenuOverlay()
            }
            if app.showThemeMenu {
                ThemeMenuOverlay()
            }
        }
        .onChange(of: scenePhase) { phase in
            if phase == .active {
                app.refreshDayIfNeeded()
            }
        }
    }
}

struct InlineLanguageSwitchView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        if app.selectedLangs.count > 1 {
            let dense = app.selectedLangs.count >= 5
            let pt = app.textSize.tilePt * (dense ? 0.59 : 0.68)
            HStack(spacing: dense ? 1.5 : 4) {
                ForEach(Array(app.selectedLangs.enumerated()), id: \.element.id) { idx, lg in
                    if idx > 0 {
                        Text("·")
                            .font(uiFont(size: pt))
                            .foregroundColor(app.palette.dim)
                    }
                    Button(action: { app.setActiveLang(lg) }) {
                        Text(lg.rawValue)
                            .font(uiFont(size: pt))
                            .foregroundColor(lg == app.activeLang ? app.palette.fg : app.palette.dim)
                            .padding(.horizontal, dense ? 2 : 3)
                            .padding(.vertical, 2)
                    }
                    .buttonStyle(.plain)
                }
            }
        }
    }
}

struct ScreenHeader: View {
    @EnvironmentObject var app: AppState
    let title: String
    var onBack: (() -> Void)? = nil
    var onTitleTap: (() -> Void)? = nil
    var showLangSwitch: Bool = false
    var showThemeButton: Bool = false
    var trailing: String? = nil
    var onTrailing: (() -> Void)? = nil
    var drawRule: Bool = true
    var insetRule: Bool = false

    var body: some View {
        VStack(spacing: 0) {
            HStack(alignment: .center, spacing: 12) {
                Button(action: {
                    if let onBack { onBack() }
                    else if let onTitleTap { onTitleTap() }
                }) {
                    HStack(spacing: 10) {
                        if onBack != nil {
                            Text("←")
                                .font(uiFont(size: app.textSize.tilePt * 0.78))
                                .foregroundColor(app.palette.dim)
                        }
                        Text(title)
                            .font(app.palette.paper
                                  ? poemFont(choice: app.fontChoice, size: app.textSize.tilePt * 0.70)
                                  : uiFont(size: app.textSize.tilePt * 0.78))
                            .foregroundColor(app.palette.dim)
                            .lineLimit(1)
                    }
                }
                .buttonStyle(.plain)
                .disabled(onBack == nil && onTitleTap == nil)

                Spacer()

                if showLangSwitch {
                    InlineLanguageSwitchView()
                }

                if showThemeButton {
                    DiscreetThemeButtonView()
                }

                if let trailing {
                    Button(action: { onTrailing?() }) {
                        Text(trailing)
                            .font(uiFont(size: app.textSize.tilePt * 0.85))
                            .foregroundColor(app.palette.dim)
                            .padding(.leading, 8)
                            .padding(.vertical, 4)
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, rowPadH)
            .padding(.vertical, app.palette.paper ? 13 : 14)

            if drawRule {
                ReaderRule()
                    .padding(.horizontal, insetRule ? rowPadH : 0)
            }
        }
    }
}

struct ReaderRule: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        if app.palette.tiles {
            Spacer().frame(height: 4)
        } else {
            Rectangle()
                .fill(app.palette.rule)
                .frame(height: 1)
        }
    }
}

struct ReaderRow: View {
    @EnvironmentObject var app: AppState
    let text: String
    var secondary: String? = nil
    var sizePt: CGFloat? = nil
    var inSheet: Bool = false
    let action: () -> Void

    var body: some View {
        let p = app.palette
        let pt = sizePt ?? app.textSize.tilePt
        let useCard = p.tiles && !inSheet

        Button(action: action) {
            VStack(alignment: .leading, spacing: 3) {
                Text(text)
                    .font(uiFont(size: pt))
                    .foregroundColor(p.fg)
                    .lineLimit(1)
                if let secondary, !secondary.isEmpty {
                    Text(secondary)
                        .font(uiFont(size: app.textSize.tilePt * 0.60))
                        .foregroundColor(p.dim)
                        .lineLimit(1)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, useCard ? (rowPadH - tileGap) : rowPadH)
            .padding(.vertical, rowPadV)
            .background(useCard ? p.tile : Color.clear)
            .clipShape(RoundedRectangle(cornerRadius: useCard ? tileCorner : 0, style: .continuous))
            .padding(.horizontal, useCard ? tileGap : 0)
            .padding(.vertical, useCard ? 4 : 0)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

struct HangingVerseText: View {
    let verse: String
    var prose: Bool = false
    let fontChoice: FontChoice
    let sizePt: CGFloat
    let colorHex: UInt32

    private var attributed: AttributedString {
        let uiF = poemUiFont(choice: fontChoice, size: sizePt)
        let style = NSMutableParagraphStyle()
        let displayStr: String
        if prose {
            style.firstLineHeadIndent = 0
            style.headIndent = 0
            style.lineSpacing = sizePt * 0.34
            displayStr = verse.trimmingCharacters(in: .whitespacesAndNewlines)
        } else {
            var emCount = 0
            var rest = verse[...]
            while rest.first == "\u{2003}" {
                emCount += 1
                rest.removeFirst()
            }
            let clamped = CGFloat(min(emCount, 5))
            style.firstLineHeadIndent = sizePt * 0.95 * clamped
            style.headIndent = sizePt * (0.95 * clamped + 1.45)
            style.lineSpacing = sizePt * 0.28
            displayStr = String(rest)
        }
        let r = CGFloat((colorHex >> 16) & 0xFF) / 255.0
        let g = CGFloat((colorHex >> 8) & 0xFF) / 255.0
        let b = CGFloat(colorHex & 0xFF) / 255.0
        let ns = NSAttributedString(
            string: displayStr.isEmpty ? " " : displayStr,
            attributes: [
                .font: uiF,
                .foregroundColor: UIColor(red: r, green: g, blue: b, alpha: 1.0),
                .paragraphStyle: style,
            ]
        )
        return (try? AttributedString(ns, including: \.uiKit)) ?? AttributedString(displayStr)
    }

    var body: some View {
        Text(attributed)
            .frame(maxWidth: .infinity, alignment: .leading)
            .fixedSize(horizontal: false, vertical: true)
    }
}

struct PoemScreenView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        let dates = app.pastDates
        let earliest = dates.last ?? app.today
        let isPast = app.selectedDate != app.today
        let poem = PoemStore.shared.poem(for: app.selectedDate, lang: app.activeLang)

        VStack(spacing: 0) {
            ScreenHeader(
                title: PoemCalendar.formatDayMonth(app.selectedDate),
                onBack: isPast ? { app.selectedDate = app.today } : nil,
                onTitleTap: (!isPast && dates.count > 1) ? { app.route = .previousDays } : nil,
                showLangSwitch: true,
                showThemeButton: true,
                trailing: "⋯",
                onTrailing: { app.showMenu = true },
                drawRule: app.palette.paper,
                insetRule: app.palette.paper
            )

            ScrollViewReader { proxy in
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        Color.clear.frame(height: 1).id("top")

                        if let poem {
                            Text(poem.title)
                                .font(poemFont(choice: app.fontChoice, size: app.textSize.versePt * 1.24))
                                .foregroundColor(app.palette.fg)
                                .lineSpacing(4)
                                .padding(.top, app.palette.paper ? 20 : 16)

                            Text(poem.author)
                                .font(app.palette.paper
                                      ? poemFont(choice: app.fontChoice, size: app.textSize.tilePt * 0.68)
                                      : uiFont(size: app.textSize.tilePt * 0.68))
                                .foregroundColor(app.palette.dim)
                                .padding(.top, 6)

                            if app.palette.paper {
                                Spacer().frame(height: 14)
                                Rectangle()
                                    .fill(app.palette.accent.opacity(0.58))
                                    .frame(width: 34, height: 1)
                                Spacer().frame(height: 22)
                            } else {
                                Spacer().frame(height: 28)
                            }

                            let stanzas = poem.text.components(separatedBy: "\n\n")
                            ForEach(Array(stanzas.enumerated()), id: \.offset) { sIdx, stanza in
                                if sIdx > 0 {
                                    Spacer().frame(height: poem.isProse ? 16 : 20)
                                }
                                if poem.isProse {
                                    HangingVerseText(
                                        verse: stanza.replacingOccurrences(of: "\n", with: " "),
                                        prose: true,
                                        fontChoice: app.fontChoice,
                                        sizePt: app.textSize.versePt,
                                        colorHex: app.palette.fgHex
                                    )
                                } else {
                                    let lines = stanza.components(separatedBy: "\n")
                                    VStack(alignment: .leading, spacing: 2) {
                                        ForEach(Array(lines.enumerated()), id: \.offset) { _, line in
                                            HangingVerseText(
                                                verse: line,
                                                prose: false,
                                                fontChoice: app.fontChoice,
                                                sizePt: app.textSize.versePt,
                                                colorHex: app.palette.fgHex
                                            )
                                        }
                                    }
                                }
                            }

                            if !poem.colophon.isEmpty {
                                Text(app.palette.paper ? "— \(poem.colophon)" : poem.colophon)
                                    .font(app.palette.paper
                                          ? poemFont(choice: app.fontChoice, size: app.textSize.tilePt * 0.58)
                                          : uiFont(size: app.textSize.tilePt * 0.58))
                                    .foregroundColor(app.palette.dim)
                                    .padding(.top, 28)
                            }
                        }

                        if isPast {
                            Spacer().frame(height: 32)
                            ReaderRule().padding(.horizontal, -rowPadH)
                            HStack(spacing: 0) {
                                if app.selectedDate > earliest,
                                   let prev = Calendar.current.date(byAdding: .day, value: -1, to: app.selectedDate) {
                                    ReaderRow(text: L("previous_day"), sizePt: app.textSize.tilePt * 0.78) {
                                        app.selectedDate = prev
                                    }
                                }
                                if let next = Calendar.current.date(byAdding: .day, value: 1, to: app.selectedDate),
                                   next <= app.today {
                                    ReaderRow(
                                        text: next == app.today ? L("today") : L("next_day"),
                                        sizePt: app.textSize.tilePt * 0.78
                                    ) {
                                        app.selectedDate = next
                                    }
                                }
                            }
                            .padding(.horizontal, -rowPadH)
                        }

                        Spacer().frame(height: 36)
                    }
                    .padding(.horizontal, rowPadH)
                    .textSelection(.enabled)
                }
                .onChange(of: app.selectedDate) { _ in proxy.scrollTo("top", anchor: .top) }
                .onChange(of: app.activeLang) { _ in proxy.scrollTo("top", anchor: .top) }
            }
        }
    }
}

struct LanguagesScreenView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        VStack(spacing: 0) {
            ScreenHeader(title: L("poem_language"), onBack: { app.route = app.returnFromLanguagesTo })
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    ForEach(Array(PoemLang.allCases.enumerated()), id: \.element.id) { idx, lg in
                        if idx > 0 { ReaderRule() }
                        let checked = app.selectedLangs.contains(lg)
                        let label = (checked ? "✓  " : "    ") + lg.nativeName
                        ReaderRow(text: label) {
                            app.togglePoemLang(lg)
                        }
                    }
                }
                .padding(.bottom, 24)
            }
        }
    }
}

struct PreviousDaysView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        let dates = app.pastDates
        let yesterday = Calendar.current.date(byAdding: .day, value: -1, to: app.today)

        VStack(spacing: 0) {
            ScreenHeader(
                title: L("previous_days"),
                onBack: { app.route = .poem },
                showLangSwitch: true
            )
            ScrollView {
                LazyVStack(spacing: 0) {
                    ForEach(dates, id: \.self) { d in
                        let p = PoemStore.shared.poem(for: d, lang: app.activeLang)
                        let dayWord: String = {
                            if d == app.today { return L("today") }
                            if d == yesterday { return L("yesterday") }
                            return PoemCalendar.formatDayMonth(d)
                        }()
                        let sub = p != nil ? "\(dayWord) · \(p!.author)" : dayWord
                        ReaderRow(text: p?.title ?? dayWord, secondary: sub) {
                            app.selectedDate = d
                            app.route = .poem
                        }
                    }
                }
                .padding(.bottom, 24)
            }
        }
    }
}

struct SettingsScreenView: View {
    @EnvironmentObject var app: AppState

    private var fontLabel: String {
        switch app.fontChoice {
        case .serif: return L("font_serif")
        case .sans: return L("font_sans")
        case .mono: return L("font_mono")
        }
    }

    private var sizeLabel: String {
        switch app.textSize {
        case .small: return L("size_small")
        case .medium: return L("size_medium")
        case .large: return L("size_large")
        }
    }

    var body: some View {
        VStack(spacing: 0) {
            ScreenHeader(title: L("settings"), onBack: { app.route = .poem })
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    ReaderRow(text: app.selectedSummary, secondary: L("poem_language")) {
                        app.returnFromLanguagesTo = .settings
                        app.route = .languages
                    }
                    ReaderRule()
                    ReaderRow(text: L("theme_\(app.theme.rawValue)"), secondary: L("colours")) {
                        app.showThemeMenu = true
                    }
                    ReaderRule()
                    ReaderRow(text: fontLabel, secondary: L("font")) {
                        app.cycleFont()
                    }
                    ReaderRule()
                    ReaderRow(text: sizeLabel, secondary: L("text_size")) {
                        app.cycleTextSize()
                    }
                    ReaderRule()
                    Text(L("about_line"))
                        .font(uiFont(size: app.textSize.tilePt * 0.58))
                        .foregroundColor(app.palette.dim)
                        .padding(.horizontal, rowPadH)
                        .padding(.vertical, 20)
                }
            }
        }
    }
}

struct SheetItem: Identifiable {
    let id = UUID()
    let label: String
    var secondary: String? = nil
    let action: () -> Void
}

struct ReaderMenuSheet: View {
    @EnvironmentObject var app: AppState
    let title: String?
    let items: [SheetItem]
    var footer: [SheetItem] = []
    let onDismiss: () -> Void

    var body: some View {
        let p = app.palette
        ZStack(alignment: .bottom) {
            p.bg.opacity(0.62)
                .ignoresSafeArea()
                .onTapGesture(perform: onDismiss)

            VStack(alignment: .leading, spacing: 0) {
                if p.tiles {
                    Spacer().frame(height: 10)
                } else if p.paper {
                    Rectangle().fill(p.accent.opacity(0.62)).frame(height: 1)
                    Spacer().frame(height: 2.5)
                    Rectangle().fill(p.fg.opacity(0.18)).frame(height: 0.6)
                } else {
                    Rectangle().fill(p.fg).frame(height: 1)
                }
                if let title {
                    Text(title)
                        .font(uiFont(size: app.textSize.tilePt * 0.60))
                        .foregroundColor(p.dim)
                        .padding(.horizontal, rowPadH)
                        .padding(.top, 14)
                        .padding(.bottom, 2)
                }
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        ForEach(items) { item in
                            ReaderRow(text: item.label, secondary: item.secondary, inSheet: true) {
                                onDismiss()
                                item.action()
                            }
                        }
                        if !footer.isEmpty {
                            Rectangle()
                                .fill(p.tiles ? p.press : p.rule)
                                .frame(height: 1)
                                .padding(.horizontal, p.tiles ? rowPadH : 0)
                                .padding(.vertical, 6)
                            ForEach(footer) { item in
                                ReaderRow(
                                    text: item.label,
                                    secondary: item.secondary,
                                    sizePt: app.textSize.tilePt * 0.78,
                                    inSheet: true
                                ) {
                                    onDismiss()
                                    item.action()
                                }
                            }
                        }
                        Spacer().frame(height: 12)
                    }
                }
                .frame(maxHeight: 440)
            }
            .frame(maxWidth: 680)
            .background(p.tiles ? p.tile : p.bg)
            .clipShape(RoundedRectangle(cornerRadius: p.tiles ? 26 : 0, style: .continuous))
            .padding(.horizontal, p.tiles ? tileGap : 0)
        }
    }
}

struct MainMenuOverlay: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        let dates = app.pastDates
        let nextTheme = app.theme.next
        var items: [SheetItem] = []

        if app.selectedDate != app.today {
            items.append(SheetItem(label: L("today"), secondary: PoemCalendar.formatDayMonth(app.today)) {
                app.jumpToToday()
            })
        }
        if let currentPoem = PoemStore.shared.poem(for: app.selectedDate, lang: app.activeLang) {
            items.append(SheetItem(label: L("share_text")) {
                let text = PoemShare.plainText(for: currentPoem)
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) {
                    PoemShare.presentShareSheet(items: [text])
                }
            })
            items.append(SheetItem(label: L("share_pdf")) {
                if let url = PoemShare.makePdfFile(for: currentPoem, fontChoice: app.fontChoice) {
                    DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) {
                        PoemShare.presentShareSheet(items: [url])
                    }
                }
            })
        }
        if dates.count > 1 {
            let yPoem = Calendar.current.date(byAdding: .day, value: -1, to: app.today)
                .flatMap { PoemStore.shared.poem(for: $0, lang: app.activeLang) }
            items.append(SheetItem(label: L("previous_days"), secondary: yPoem?.title) {
                app.route = .previousDays
            })
        }
        items.append(SheetItem(label: L("poem_language"), secondary: app.selectedSummary) {
            app.returnFromLanguagesTo = .poem
            app.route = .languages
        })

        let footer: [SheetItem] = [
            SheetItem(label: L("theme_\(nextTheme.rawValue)"), secondary: L("colours")) {
                app.setTheme(nextTheme)
            },
            SheetItem(label: L("settings")) {
                app.route = .settings
            },
        ]

        return ReaderMenuSheet(title: nil, items: items, footer: footer) {
            app.showMenu = false
        }
    }
}

struct ThemeMenuOverlay: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        let items = Palettes.all.map { pal in
            let prefix = pal.mode == app.theme ? "✓  " : "    "
            return SheetItem(label: prefix + L("theme_\(pal.mode.rawValue)")) { app.setTheme(pal.mode) }
        }
        return ReaderMenuSheet(title: L("colours"), items: items) {
            app.showThemeMenu = false
        }
    }
}
