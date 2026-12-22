import SwiftUI
import UIKit

enum PoemShare {
    private static let pageW: CGFloat = 595
    private static let pageH: CGFloat = 842
    private static let side: CGFloat = 72
    private static let top: CGFloat = 76
    private static let bottom: CGFloat = 72

    static func plainText(for poem: Poem) -> String {
        var out = "\(poem.title)\n\(poem.author)\n\n\(poem.text)"
        if !poem.colophon.isEmpty {
            out += "\n\n\(poem.colophon)"
        }
        return out
    }

    static func pdfFileName(for poem: Poem) -> String {
        let raw = "\(poem.author)-\(poem.title)"
            .folding(options: [.diacriticInsensitive, .caseInsensitive], locale: .current)
        let allowed = CharacterSet.alphanumerics
        let parts = raw.unicodeScalars.map { allowed.contains($0) ? String($0).lowercased() : "-" }
        let collapsed = parts.joined().replacingOccurrences(of: "-+", with: "-", options: .regularExpression)
            .trimmingCharacters(in: CharacterSet(charactersIn: "-"))
        let slug = String(collapsed.prefix(56)).trimmingCharacters(in: CharacterSet(charactersIn: "-"))
        return "readers-poems-\(slug.isEmpty ? "poem-\(poem.day)" : slug).pdf"
    }

    static func makePdfFile(for poem: Poem, fontChoice: FontChoice) -> URL? {
        let poemFaceName: String = {
            switch fontChoice {
            case .serif: return "Literata-Regular"
            case .sans: return "Roboto-Light"
            case .mono: return "RobotoMono-Regular"
            }
        }()
        let titleFont = UIFont(name: poemFaceName, size: 19) ?? UIFont.systemFont(ofSize: 19)
        let authorFont = UIFont(name: "Roboto-Light", size: 11.5) ?? UIFont.systemFont(ofSize: 11.5)
        let verseFont = UIFont(name: poemFaceName, size: 11.5) ?? UIFont.systemFont(ofSize: 11.5)
        let colophonFont = UIFont(name: "Roboto-Light", size: 9.5) ?? UIFont.systemFont(ofSize: 9.5)
        let footerFont = UIFont(name: "Roboto-Light", size: 9) ?? UIFont.systemFont(ofSize: 9)

        let contentW = pageW - 2 * side
        let limitY = pageH - bottom

        func measureAndBuild(_ text: String, font: UIFont, color: UIColor, lineSpacing: CGFloat, hanging: Bool = false) -> (NSAttributedString, CGFloat) {
            let para = NSMutableParagraphStyle()
            para.lineSpacing = lineSpacing
            para.headIndent = hanging ? 14 : 0
            para.firstLineHeadIndent = 0
            let attr = NSAttributedString(string: text, attributes: [
                .font: font,
                .foregroundColor: color,
                .paragraphStyle: para,
            ])
            let rect = attr.boundingRect(
                with: CGSize(width: contentW, height: .greatestFiniteMagnitude),
                options: [.usesLineFragmentOrigin, .usesFontLeading],
                context: nil
            )
            return (attr, ceil(rect.height))
        }

        // Build sequential blocks: header + stanzas + colophon
        struct Block {
            let attr: NSAttributedString
            let height: CGFloat
            let gapBefore: CGFloat
        }
        var blocks: [Block] = []
        let (tAttr, tH) = measureAndBuild(poem.title, font: titleFont, color: .black, lineSpacing: 3)
        blocks.append(Block(attr: tAttr, height: tH, gapBefore: 0))
        let (aAttr, aH) = measureAndBuild(poem.author, font: authorFont, color: UIColor(white: 0.38, alpha: 1), lineSpacing: 2)
        blocks.append(Block(attr: aAttr, height: aH, gapBefore: 6))

        let stanzas = poem.text.components(separatedBy: "\n\n")
        for (idx, stanza) in stanzas.enumerated() {
            let body = poem.isProse ? stanza.replacingOccurrences(of: "\n", with: " ") : stanza
            let (sAttr, sH) = measureAndBuild(body, font: verseFont, color: .black, lineSpacing: 5, hanging: !poem.isProse)
            blocks.append(Block(attr: sAttr, height: sH, gapBefore: idx == 0 ? 24 : 14))
        }
        if !poem.colophon.isEmpty {
            let (cAttr, cH) = measureAndBuild(poem.colophon, font: colophonFont, color: UIColor(white: 0.45, alpha: 1), lineSpacing: 2)
            blocks.append(Block(attr: cAttr, height: cH, gapBefore: 22))
        }

        // Group blocks into pages
        var pages: [[Block]] = [[]]
        var curY = top
        for b in blocks {
            let needed = (pages[pages.count - 1].isEmpty ? 0 : b.gapBefore) + b.height
            if curY + needed > limitY && !pages[pages.count - 1].isEmpty {
                pages.append([b])
                curY = top + b.height
            } else {
                pages[pages.count - 1].append(b)
                curY += needed
            }
        }

        let bounds = CGRect(x: 0, y: 0, width: pageW, height: pageH)
        let renderer = UIGraphicsPDFRenderer(bounds: bounds)
        let data = renderer.pdfData { ctx in
            let total = pages.count
            for (pIdx, pageBlocks) in pages.enumerated() {
                ctx.beginPage()
                UIColor.white.setFill()
                ctx.fill(bounds)
                var y = top
                for (bIdx, b) in pageBlocks.enumerated() {
                    if bIdx > 0 { y += b.gapBefore }
                    b.attr.draw(in: CGRect(x: side, y: y, width: contentW, height: b.height + 4))
                    y += b.height
                }
                if total > 1 {
                    let fPara = NSMutableParagraphStyle()
                    fPara.alignment = .center
                    let fAttr = NSAttributedString(string: "\(pIdx + 1) / \(total)", attributes: [
                        .font: footerFont,
                        .foregroundColor: UIColor(white: 0.53, alpha: 1),
                        .paragraphStyle: fPara,
                    ])
                    fAttr.draw(in: CGRect(x: side, y: pageH - 42, width: contentW, height: 16))
                }
            }
        }

        let url = FileManager.default.temporaryDirectory.appendingPathComponent(pdfFileName(for: poem))
        do {
            try data.write(to: url, options: .atomic)
            return url
        } catch {
            return nil
        }
    }

    @MainActor
    static func presentShareSheet(items: [Any]) {
        guard let scene = UIApplication.shared.connectedScenes.first as? UIWindowScene,
              let root = scene.windows.first(where: { $0.isKeyWindow })?.rootViewController ?? scene.windows.first?.rootViewController else {
            return
        }
        var topVC = root
        while let presented = topVC.presentedViewController {
            topVC = presented
        }
        let activity = UIActivityViewController(activityItems: items, applicationActivities: nil)
        if let pop = activity.popoverPresentationController {
            pop.sourceView = topVC.view
            pop.sourceRect = CGRect(x: topVC.view.bounds.midX, y: 64, width: 1, height: 1)
            pop.permittedArrowDirections = []
        }
        topVC.present(activity, animated: true)
    }
}
