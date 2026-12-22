import SwiftUI
import WidgetKit

@main
struct ReadersPoemsApp: App {
    @StateObject private var app = AppState()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(app)
                .preferredColorScheme(app.palette.isDark ? .dark : .light)
                .onOpenURL { url in
                    if url.scheme == "readerspoems" {
                        if let comps = URLComponents(url: url, resolvingAgainstBaseURL: false),
                           let langVal = comps.queryItems?.first(where: { $0.name == "lang" })?.value,
                           let parsed = PoemLang(rawValue: langVal) {
                            app.setActiveLang(parsed)
                        }
                        app.jumpToToday()
                    }
                }
        }
    }
}

enum AppRoute {
    case poem
    case previousDays
    case languages
    case settings
}

@MainActor
final class AppState: ObservableObject {
    @Published var selectedLangs: [PoemLang]
    @Published var activeLang: PoemLang
    @Published var theme: ThemeMode
    @Published var fontChoice: FontChoice
    @Published var textSize: TextSizeChoice
    @Published var today: Date
    @Published var selectedDate: Date
    @Published var route: AppRoute = .poem
    @Published var returnFromLanguagesTo: AppRoute = .poem
    @Published var showMenu: Bool = false
    @Published var showThemeMenu: Bool = false

    private let defaults = UserDefaults.standard

    var palette: Palette { Palettes.of(theme) }

    var selectedSummary: String {
        selectedLangs.map(\.nativeName).joined(separator: " · ")
    }

    var pastDates: [Date] {
        PoemCalendar.pastDates(today: today)
    }

    init() {
        let now = PoemCalendar.startOfDay()
        self.today = now
        self.selectedDate = now

        let fallback = PoemLang.defaultForDevice()
        let savedList = (defaults.string(forKey: "poem_langs") ?? "")
            .split(separator: ",")
            .compactMap { PoemLang(rawValue: String($0).trimmingCharacters(in: .whitespaces)) }
        let savedSingle = defaults.string(forKey: "poem_lang").flatMap(PoemLang.init(rawValue:))

        let resolvedList: [PoemLang]
        if !savedList.isEmpty {
            resolvedList = PoemLang.allCases.filter { savedList.contains($0) }
        } else if let s = savedSingle {
            resolvedList = [s]
        } else {
            resolvedList = [fallback]
        }
        self.selectedLangs = resolvedList
        self.activeLang = (savedSingle != nil && resolvedList.contains(savedSingle!)) ? savedSingle! : resolvedList[0]

        if let rawTheme = defaults.string(forKey: "theme"), let th = ThemeMode(rawValue: rawTheme) {
            self.theme = th
        } else {
            self.theme = .paper
        }

        if let rawFont = defaults.string(forKey: "font"), let fc = FontChoice(rawValue: rawFont) {
            self.fontChoice = fc
        } else {
            self.fontChoice = .serif
        }

        if let rawSize = defaults.string(forKey: "text_size"), let sz = TextSizeChoice(rawValue: rawSize) {
            self.textSize = sz
        } else {
            self.textSize = .medium
        }

        applyLaunchArguments()
    }

    private func applyLaunchArguments() {
        let args = ProcessInfo.processInfo.arguments
        if let i = args.firstIndex(of: "-poemLang"), i + 1 < args.count {
            let parts = args[i + 1].split(separator: ",").compactMap { PoemLang(rawValue: String($0)) }
            if !parts.isEmpty {
                self.selectedLangs = PoemLang.allCases.filter { parts.contains($0) }
                self.activeLang = parts[0]
            }
        }
        if let i = args.firstIndex(of: "-theme"), i + 1 < args.count,
           let th = ThemeMode(rawValue: args[i + 1].uppercased()) {
            self.theme = th
        }
        if let i = args.firstIndex(of: "-scene"), i + 1 < args.count {
            switch args[i + 1] {
            case "previous":
                self.route = .previousDays
            case "yesterday":
                if let y = Calendar.current.date(byAdding: .day, value: -1, to: today),
                   pastDates.contains(y) {
                    self.selectedDate = y
                }
            case "languages":
                self.route = .languages
            case "menu":
                self.showMenu = true
            case "settings":
                self.route = .settings
            case "terracotta":
                self.theme = .terracotta
            case "dark":
                self.theme = .dark
            default:
                self.route = .poem
            }
        }
    }

    func refreshDayIfNeeded() {
        let now = PoemCalendar.startOfDay()
        if now != today {
            today = now
            selectedDate = now
        }
    }

    func jumpToToday() {
        refreshDayIfNeeded()
        selectedDate = today
        route = .poem
        showMenu = false
    }

    func setActiveLang(_ lang: PoemLang) {
        if !selectedLangs.contains(lang) {
            selectedLangs = PoemLang.allCases.filter { selectedLangs.contains($0) || $0 == lang }
        }
        activeLang = lang
        persistLangs()
    }

    func togglePoemLang(_ lang: PoemLang) {
        if selectedLangs.contains(lang) {
            guard selectedLangs.count > 1 else { return }
            selectedLangs.removeAll { $0 == lang }
            if !selectedLangs.contains(activeLang) {
                activeLang = selectedLangs[0]
            }
        } else {
            selectedLangs = PoemLang.allCases.filter { selectedLangs.contains($0) || $0 == lang }
            activeLang = lang
        }
        persistLangs()
    }

    private func persistLangs() {
        defaults.set(selectedLangs.map(\.rawValue).joined(separator: ","), forKey: "poem_langs")
        defaults.set(activeLang.rawValue, forKey: "poem_lang")
        WidgetCenter.shared.reloadAllTimelines()
    }

    func setTheme(_ newTheme: ThemeMode) {
        theme = newTheme
        defaults.set(newTheme.rawValue, forKey: "theme")
        WidgetCenter.shared.reloadAllTimelines()
    }

    func cycleFont() {
        fontChoice = fontChoice.next
        defaults.set(fontChoice.rawValue, forKey: "font")
    }

    func cycleTextSize() {
        textSize = textSize.next
        defaults.set(textSize.rawValue, forKey: "text_size")
    }
}
