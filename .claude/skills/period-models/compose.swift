// compose.swift <picked.tsv> <renders dir> <out dir> [view=quarter]
// One labelled contact sheet per period, <out>/<NN>_<Period>.png: a title bar (the period in
// English and Chinese), then the period's species in a 4-wide grid, each its render
// (<renders>/<id>_<view>.png) with its name, Chinese name, scientific name and why it was picked
// (gold: a key species of the tree, starting the group named; grey: one of the period's largest).
// Run: swift .claude/skills/period-models/compose.swift picked.tsv out/renders out/sheets
import AppKit

let args = CommandLine.arguments
guard args.count >= 4 else { print("usage: compose.swift picked.tsv renders out [view]"); exit(1) }
let view = args.count > 4 ? args[4] : "quarter"
let zhAge = ["Ediacaran": "埃迪卡拉纪", "Cambrian": "寒武纪", "Ordovician": "奥陶纪", "Silurian": "志留纪",
             "Devonian": "泥盆纪", "Carboniferous": "石炭纪", "Permian": "二叠纪", "Triassic": "三叠纪",
             "Jurassic": "侏罗纪", "Cretaceous": "白垩纪", "Paleogene": "古近纪", "Neogene": "新近纪",
             "Quaternary": "第四纪"]
let order = ["Ediacaran", "Cambrian", "Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian",
             "Triassic", "Jurassic", "Cretaceous", "Paleogene", "Neogene", "Quaternary"]

struct Row { let age, id, name, sci, why, zh: String }
var rows: [Row] = []
for line in (try! String(contentsOfFile: args[1], encoding: .utf8)).split(separator: "\n") {
    let f = line.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
    if f.count >= 7 { rows.append(Row(age: f[0], id: f[1], name: f[3], sci: f[4], why: f[5], zh: f[6])) }
}
try? FileManager.default.createDirectory(atPath: args[3], withIntermediateDirectories: true)

let cols = 4, cell: CGFloat = 520, label: CGFloat = 96, pad: CGFloat = 16, title: CGFloat = 90
let bg = NSColor(calibratedRed: 0.09, green: 0.11, blue: 0.13, alpha: 1)
func text(_ s: String, _ size: CGFloat, _ color: NSColor, bold: Bool = false, italic: Bool = false) -> NSAttributedString {
    var font = bold ? NSFont.boldSystemFont(ofSize: size) : NSFont.systemFont(ofSize: size)
    if italic { font = NSFontManager.shared.convert(font, toHaveTrait: .italicFontMask) }
    let p = NSMutableParagraphStyle(); p.lineBreakMode = .byTruncatingTail
    return NSAttributedString(string: s, attributes: [.font: font, .foregroundColor: color, .paragraphStyle: p])
}

for (n, age) in order.enumerated() {
    let list = rows.filter { $0.age == age }
    if list.isEmpty { continue }
    let nrows = (list.count + cols - 1) / cols
    let W = pad + CGFloat(cols) * (cell + pad)
    let H = title + CGFloat(nrows) * (cell + label + pad) + pad
    guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8,
                                     samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                                     bytesPerRow: 0, bitsPerPixel: 0) else { continue }
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    bg.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
    text("\(age)  \(zhAge[age] ?? "")", 46, .white, bold: true).draw(at: NSPoint(x: pad + 8, y: H - title + 18))
    for (i, r) in list.enumerated() {
        let x = pad + CGFloat(i % cols) * (cell + pad)
        let yTop = H - title - CGFloat(i / cols) * (cell + label + pad)
        let imgRect = NSRect(x: x, y: yTop - cell, width: cell, height: cell)
        if let img = NSImage(contentsOfFile: "\(args[2])/\(r.id)_\(view).png") {
            img.draw(in: imgRect)
        } else {
            NSColor.darkGray.setFill(); imgRect.fill()
            text("no render", 24, .white).draw(at: NSPoint(x: x + 20, y: yTop - cell / 2))
        }
        let key = r.why != "largest"
        let gold = NSColor(calibratedRed: 0.95, green: 0.78, blue: 0.3, alpha: 1)
        if key { gold.setStroke(); let b = NSBezierPath(rect: imgRect.insetBy(dx: 2, dy: 2)); b.lineWidth = 4; b.stroke() }
        let zh = r.zh == "-" ? "" : "  \(r.zh)"
        text("\(r.name)\(zh)", 26, .white, bold: true).draw(in: NSRect(x: x + 4, y: yTop - cell - 36, width: cell - 8, height: 34))
        text(r.sci == "-" ? r.id : r.sci, 20, NSColor(white: 0.75, alpha: 1), italic: true)
            .draw(in: NSRect(x: x + 4, y: yTop - cell - 64, width: cell - 8, height: 28))
        let why = key ? (r.why == "landmark" ? "★ key species · landmark" : "★ key species · first of \(r.why)") : "largest of its group"
        text(why, 18, key ? gold : NSColor(white: 0.55, alpha: 1)).draw(in: NSRect(x: x + 4, y: yTop - cell - 90, width: cell - 8, height: 24))
    }
    NSGraphicsContext.restoreGraphicsState()
    let path = String(format: "%@/%02d_%@.png", args[3], n + 1, age)
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
    print("\(path)  (\(list.count) species)")
}
