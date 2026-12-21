import SwiftUI
import WidgetKit

struct PoemEntry: TimelineEntry {
    let date: Date
    let title: String
    let author: String
    let langCode: String
}

struct PoemTimelineProvider: TimelineProvider {
    private func entry(for date: Date) -> PoemEntry {
        let lang = PoemLang.defaultForDevice()
        let poem = PoemStore.shared.poem(for: date, lang: lang)
        return PoemEntry(
            date: date,
            title: poem?.title ?? "Reader’s Poems",
            author: poem?.author ?? "",
            langCode: lang.rawValue
        )
    }

    func placeholder(in context: Context) -> PoemEntry {
        entry(for: Date())
    }

    func getSnapshot(in context: Context, completion: @escaping (PoemEntry) -> Void) {
        completion(entry(for: Date()))
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<PoemEntry>) -> Void) {
        let now = Date()
        let cal = Calendar.current
        let todayStart = cal.startOfDay(for: now)
        let tomorrow = cal.date(byAdding: .day, value: 1, to: todayStart) ?? now.addingTimeInterval(86400)
        let refreshAt = cal.date(byAdding: .minute, value: 1, to: tomorrow) ?? tomorrow
        let current = entry(for: now)
        completion(Timeline(entries: [current], policy: .after(refreshAt)))
    }
}

private extension View {
    @ViewBuilder
    func soberWidgetBackground(_ color: Color) -> some View {
        if #available(iOSApplicationExtension 17.0, *) {
            self.containerBackground(color, for: .widget)
        } else {
            self.background(color)
        }
    }
}

struct PoemWidgetEntryView: View {
    @Environment(\.widgetFamily) private var family
    var entry: PoemEntry

    var body: some View {
        switch family {
        case .accessoryRectangular:
            VStack(alignment: .leading, spacing: 2) {
                Text(entry.title)
                    .font(.system(size: 14, weight: .regular))
                    .lineLimit(2)
                if !entry.author.isEmpty {
                    Text(entry.author)
                        .font(.system(size: 12, weight: .light))
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .widgetURL(URL(string: "readerspoems://today"))
            .soberWidgetBackground(.clear)

        default:
            VStack(alignment: .leading, spacing: 6) {
                Spacer(minLength: 0)
                Text(entry.title)
                    .font(Font.custom("Literata-Regular", size: family == .systemSmall ? 17 : 20))
                    .foregroundColor(.white)
                    .lineLimit(family == .systemSmall ? 3 : 2)
                if !entry.author.isEmpty {
                    Text(entry.author)
                        .font(Font.custom("Roboto-Light", size: 13.5))
                        .foregroundColor(.white.opacity(0.58))
                        .lineLimit(1)
                }
                Spacer(minLength: 0)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
            .padding(.horizontal, 16)
            .padding(.vertical, 12)
            .widgetURL(URL(string: "readerspoems://today"))
            .soberWidgetBackground(.black)
        }
    }
}

@main
struct ReadersPoemsWidget: Widget {
    let kind: String = "ReadersPoemsWidget"

    var body: some WidgetConfiguration {
        StaticConfiguration(kind: kind, provider: PoemTimelineProvider()) { entry in
            PoemWidgetEntryView(entry: entry)
        }
        .configurationDisplayName("Reader’s Poems")
        .description("Today’s poem title and author.")
        .supportedFamilies([.systemSmall, .systemMedium, .accessoryRectangular])
    }
}
