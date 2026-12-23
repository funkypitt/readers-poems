import Foundation
import SwiftUI

enum PoemLang: String, CaseIterable, Identifiable {
    case en, fr, de, es, pt, ru

    var id: String { rawValue }

    var nativeName: String {
        switch self {
        case .en: return "English"
        case .fr: return "français"
        case .de: return "Deutsch"
        case .es: return "español"
        case .pt: return "português"
        case .ru: return "русский"
        }
    }

    static func defaultForDevice(_ locale: Locale = .current) -> PoemLang {
        let code = String((locale.identifier.split(separator: "_").first ?? Substring(locale.identifier)).prefix(2)).lowercased()
        return PoemLang(rawValue: code) ?? .en
    }
}

enum ThemeMode: String, CaseIterable, Identifiable {
    case paper = "PAPER"
    case dark = "DARK"
    case light = "LIGHT"
    case lavande = "LAVANDE"
    case sauge = "SAUGE"
    case nordique = "NORDIQUE"
    case terracotta = "TERRACOTTA"
    case coquette = "COQUETTE"
    case militante = "MILITANTE"
    case torride = "TORRIDE"
    case nature = "NATURE"

    var id: String { rawValue }

    var next: ThemeMode {
        let all = Self.allCases
        guard let idx = all.firstIndex(of: self) else { return .paper }
        return all[(idx + 1) % all.count]
    }
}

enum FontChoice: String, CaseIterable {
    case serif = "SERIF"
    case sans = "SANS"
    case mono = "MONO"

    var next: FontChoice {
        let all = Self.allCases
        let idx = all.firstIndex(of: self) ?? 0
        return all[(idx + 1) % all.count]
    }
}

enum TextSizeChoice: String, CaseIterable {
    case small = "SMALL"
    case medium = "MEDIUM"
    case large = "LARGE"

    var next: TextSizeChoice {
        let all = Self.allCases
        let idx = all.firstIndex(of: self) ?? 1
        return all[(idx + 1) % all.count]
    }

    var tilePt: CGFloat {
        switch self {
        case .small: return 22
        case .medium: return 25
        case .large: return 29
        }
    }

    var versePt: CGFloat {
        switch self {
        case .small: return 15
        case .medium: return 17
        case .large: return 20
        }
    }
}

struct Palette {
    let mode: ThemeMode
    let bgHex: UInt32
    let fgHex: UInt32
    let accentHex: UInt32
    let onAccentHex: UInt32
    let tileHex: UInt32
    var surroundHex: UInt32? = nil
    let pressHex: UInt32
    let tiles: Bool
    var paper: Bool = false

    var bg: Color { Color(hex: bgHex) }
    var surround: Color { Color(hex: surroundHex ?? bgHex) }
    var fg: Color { Color(hex: fgHex) }
    var dim: Color { Color(hex: fgHex).opacity(paper ? 0.58 : 0.55) }
    var rule: Color { Color(hex: fgHex).opacity(paper ? 0.16 : 0.22) }
    var accent: Color { Color(hex: accentHex) }
    var onAccent: Color { Color(hex: onAccentHex) }
    var tile: Color { Color(hex: tileHex) }
    var press: Color { Color(hex: pressHex) }

    var isDark: Bool {
        let r = Double((bgHex >> 16) & 0xFF) / 255.0
        let g = Double((bgHex >> 8) & 0xFF) / 255.0
        let b = Double(bgHex & 0xFF) / 255.0
        return (0.299 * r + 0.587 * g + 0.114 * b) < 0.5
    }
}

extension Color {
    init(hex: UInt32) {
        let r = Double((hex >> 16) & 0xFF) / 255.0
        let g = Double((hex >> 8) & 0xFF) / 255.0
        let b = Double(hex & 0xFF) / 255.0
        self.init(.sRGB, red: r, green: g, blue: b, opacity: 1.0)
    }
}

enum Palettes {
    static let all: [Palette] = [
        Palette(mode: .paper, bgHex: 0xF7F1E3, fgHex: 0x221E1A, accentHex: 0x8C3B2B, onAccentHex: 0xFAF6EC, tileHex: 0xF7F1E3, surroundHex: 0xE6DDCB, pressHex: 0xEAE0CE, tiles: false, paper: true),
        Palette(mode: .dark, bgHex: 0x000000, fgHex: 0xFFFFFF, accentHex: 0xFFFFFF, onAccentHex: 0x000000, tileHex: 0x000000, pressHex: 0x000000, tiles: false),
        Palette(mode: .light, bgHex: 0xFFFFFF, fgHex: 0x000000, accentHex: 0x000000, onAccentHex: 0xFFFFFF, tileHex: 0xFFFFFF, pressHex: 0xFFFFFF, tiles: false),
        Palette(mode: .lavande, bgHex: 0x1F1A2E, fgHex: 0xF4EFFF, accentHex: 0xB8A4FF, onAccentHex: 0x1F1A2E, tileHex: 0x3B3352, pressHex: 0x5A4F78, tiles: true),
        Palette(mode: .sauge, bgHex: 0xD9E0D4, fgHex: 0x1E2A21, accentHex: 0x4C7A5B, onAccentHex: 0xFFFFFF, tileHex: 0xF7F9F4, pressHex: 0xB5C2B2, tiles: true),
        Palette(mode: .nordique, bgHex: 0x2E3440, fgHex: 0xECEFF4, accentHex: 0x88C0D0, onAccentHex: 0x2E3440, tileHex: 0x3B4252, pressHex: 0x4C566A, tiles: true),
        Palette(mode: .terracotta, bgHex: 0xE6D9CC, fgHex: 0x2B211B, accentHex: 0xC25E38, onAccentHex: 0xFFFFFF, tileHex: 0xFCF7F1, pressHex: 0xC8B6A5, tiles: true),
        Palette(mode: .coquette, bgHex: 0xF3D9DC, fgHex: 0x4A1F2B, accentHex: 0xD2455E, onAccentHex: 0xFFFFFF, tileHex: 0xFFF7F5, pressHex: 0xE7BFC6, tiles: true),
        Palette(mode: .militante, bgHex: 0xF2EEE4, fgHex: 0x121212, accentHex: 0xE8412E, onAccentHex: 0xFFFFFF, tileHex: 0xFFFFFF, pressHex: 0xD8D3C6, tiles: true),
        Palette(mode: .torride, bgHex: 0x1E0D13, fgHex: 0xF8E9E6, accentHex: 0xE02A50, onAccentHex: 0xFFF4F2, tileHex: 0x561A2C, pressHex: 0x7A2A42, tiles: true),
        Palette(mode: .nature, bgHex: 0x2B2A24, fgHex: 0xF2EFE4, accentHex: 0xD19A4E, onAccentHex: 0x2B2A24, tileHex: 0x3A4733, pressHex: 0x566650, tiles: true),
    ]

    static func of(_ mode: ThemeMode) -> Palette {
        all.first { $0.mode == mode } ?? all[0]
    }
}

struct Poem: Codable, Identifiable {
    let day: Int
    let month: Int
    let dayOfMonth: Int
    let title: String
    let author: String
    let year: Int?
    let collection: String?
    let text: String
    let prose: Bool?
    /// True when the year is approximate ("c. 1650"): a range, an uncertain or a "not later than" date.
    let yearCirca: Bool?
    /// The poem's id in the corpus ("fr-001"); its prefix is the language of the poem.
    let pid: String?

    enum CodingKeys: String, CodingKey {
        case day, month, dayOfMonth, title, author, year, collection, text, prose, yearCirca
        case pid = "id"
    }

    var id: Int { day }
    /// The abbreviation put before an approximate year, in the language of the poem.
    var circaWord: String {
        switch (pid ?? "").split(separator: "-").first.map(String.init) ?? "" {
        case "fr": return "v."
        case "de": return "um"
        case "es": return "h."
        case "ru": return "ок."
        default: return "c."
        }
    }
    var yearLabel: String? {
        guard let y = year, y > 0 else { return nil }
        return (yearCirca ?? false) ? "\(circaWord) \(y)" : String(y)
    }
    var isProse: Bool { prose ?? false }

    var colophon: String {
        let raw = (collection ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        let col = (raw.lowercased() == "none" || raw.lowercased() == "null") ? "" : raw
        if !col.isEmpty, let y = yearLabel { return "\(col), \(y)" }
        if !col.isEmpty { return col }
        if let y = yearLabel { return y }
        return ""
    }
}

enum PoemCalendar {
    private static let monthOffsets = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    private static let monthLengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    static func startOfDay(_ date: Date = Date(), calendar: Calendar = .current) -> Date {
        calendar.startOfDay(for: date)
    }

    static func dayIndex(for date: Date, calendar: Calendar = .current) -> Int {
        let comps = calendar.dateComponents([.month, .day], from: date)
        let m = min(max((comps.month ?? 1) - 1, 0), 11)
        let d = min(max(comps.day ?? 1, 1), monthLengths[m])
        return min(max(monthOffsets[m] + (d - 1), 0), 364)
    }

    static let maxPastDays = 7

    static func pastDates(today: Date, calendar: Calendar = .current) -> [Date] {
        let t = calendar.startOfDay(for: today)
        return (0...maxPastDays).compactMap { offset in
            calendar.date(byAdding: .day, value: -offset, to: t)
        }
    }

    static func formatDayMonth(_ date: Date, locale: Locale = .current) -> String {
        let lang = String(locale.identifier.prefix(2)).lowercased()
        let cal = Calendar.current
        if lang == "fr" && cal.component(.day, from: date) == 1 {
            let fmt = DateFormatter()
            fmt.locale = Locale(identifier: "fr")
            fmt.dateFormat = "MMMM"
            return "1er \(fmt.string(from: date))"
        }
        let fmt = DateFormatter()
        switch lang {
        case "fr":
            fmt.locale = Locale(identifier: "fr")
            fmt.dateFormat = "d MMMM"
        case "de":
            fmt.locale = Locale(identifier: "de")
            fmt.dateFormat = "d. MMMM"
        case "es":
            fmt.locale = Locale(identifier: "es")
            fmt.dateFormat = "d 'de' MMMM"
        case "pt":
            fmt.locale = Locale(identifier: "pt")
            fmt.dateFormat = "d 'de' MMMM"
        case "ru":
            fmt.locale = Locale(identifier: "ru")
            fmt.dateFormat = "d MMMM"
        default:
            fmt.locale = Locale(identifier: "en")
            fmt.dateFormat = "d MMMM"
        }
        return fmt.string(from: date)
    }
}

final class PoemStore {
    static let shared = PoemStore()
    private var cache: [PoemLang: [Poem]] = [:]
    private let lock = NSLock()

    func all(lang: PoemLang) -> [Poem] {
        lock.lock()
        if let hit = cache[lang] {
            lock.unlock()
            return hit
        }
        lock.unlock()

        let url = Bundle.main.url(forResource: "poems_\(lang.rawValue)", withExtension: "json")
            ?? Bundle.main.url(forResource: "poems_\(lang.rawValue)", withExtension: "json", subdirectory: "poems")
        guard let url,
              let data = try? Data(contentsOf: url),
              let decoded = try? JSONDecoder().decode([Poem].self, from: data) else {
            return []
        }

        lock.lock()
        cache[lang] = decoded
        lock.unlock()
        return decoded
    }

    func poem(for date: Date = Date(), lang: PoemLang) -> Poem? {
        let list = all(lang: lang)
        guard !list.isEmpty else { return nil }
        let idx = PoemCalendar.dayIndex(for: date)
        return list[idx % list.count]
    }
}
