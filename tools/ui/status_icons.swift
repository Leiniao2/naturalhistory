// status_icons.swift <out dir>
// The map's status icons, drawn as vectors into transparent PNGs (256 px), and an atlas of them
// (status_atlas.png, 3×2 icons, 768×512 px) that the map draws from (MovePathView's badge, MapLensOverlay):
//   food_yes     a green leaf: there is food                     (atlas top row)
//   food_no      a grey leaf crossed out: none
//   upkeep_free  a yellow smiling face: no EP upkeep there      (bottom row)
//   upkeep_half  an orange frowning face: half the upkeep
//   upkeep_full  a black angry face: the full upkeep
// Each has an outline so it reads on any ground (light round the black face).
// Run: swift tools/ui/status_icons.swift Assets/Resources/UI/Icons
import AppKit

let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "."
let S: CGFloat = 256
let ink = NSColor(calibratedRed: 0.08, green: 0.09, blue: 0.08, alpha: 0.95)

func render(_ draw: (CGContext) -> Void) -> NSBitmapImageRep {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(S), pixelsHigh: Int(S), bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    let g = NSGraphicsContext(bitmapImageRep: rep)!
    NSGraphicsContext.current = g
    g.cgContext.clear(CGRect(x: 0, y: 0, width: S, height: S))
    g.cgContext.setLineCap(.round); g.cgContext.setLineJoin(.round)
    draw(g.cgContext)
    NSGraphicsContext.restoreGraphicsState()
    return rep
}

// A leaf: pointed oval tipped up-right, with a midrib and a stalk
func leafPath() -> CGMutablePath {
    let p = CGMutablePath()
    let base = CGPoint(x: 64, y: 58), tip = CGPoint(x: 206, y: 200)
    p.move(to: base)
    p.addCurve(to: tip, control1: CGPoint(x: 40, y: 150), control2: CGPoint(x: 110, y: 205))
    p.addCurve(to: base, control1: CGPoint(x: 200, y: 110), control2: CGPoint(x: 150, y: 50))
    p.closeSubpath()
    return p
}

func leaf(_ c: CGContext, fill: NSColor, vein: NSColor, crossed: Bool) {
    let p = leafPath()
    c.addPath(p); c.setStrokeColor(ink.cgColor); c.setLineWidth(22); c.strokePath()
    c.addPath(p); c.setFillColor(fill.cgColor); c.fillPath()
    c.setStrokeColor(vein.cgColor); c.setLineWidth(8)
    c.move(to: CGPoint(x: 40, y: 34)); c.addLine(to: CGPoint(x: 178, y: 172)); c.strokePath()   // stalk and midrib
    for (a, b) in [((95, 89), (82, 128)), ((125, 119), (112, 160)), ((95, 89), (134, 76)), ((125, 119), (164, 106))] {
        c.move(to: CGPoint(x: a.0, y: a.1)); c.addLine(to: CGPoint(x: b.0, y: b.1)); c.strokePath()
    }
    if crossed {
        c.setStrokeColor(ink.cgColor); c.setLineWidth(34)
        c.move(to: CGPoint(x: 42, y: 214)); c.addLine(to: CGPoint(x: 214, y: 42)); c.strokePath()
        c.setStrokeColor(NSColor(calibratedRed: 0.86, green: 0.22, blue: 0.18, alpha: 1).cgColor); c.setLineWidth(18)
        c.move(to: CGPoint(x: 42, y: 214)); c.addLine(to: CGPoint(x: 214, y: 42)); c.strokePath()
    }
}

enum Mood { case happy, sad, angry }

func face(_ c: CGContext, fill: NSColor, mood: Mood) {
    let r = CGRect(x: 30, y: 30, width: 196, height: 196)
    let dark = mood == .angry
    let line = dark ? NSColor(calibratedWhite: 0.92, alpha: 1) : ink   // features and rim, light on the black face
    c.setFillColor((dark ? NSColor(calibratedWhite: 0.85, alpha: 0.95) : ink).cgColor); c.fillEllipse(in: r.insetBy(dx: -8, dy: -8))
    c.setFillColor(fill.cgColor); c.fillEllipse(in: r)
    c.setFillColor(line.cgColor)
    c.fillEllipse(in: CGRect(x: 82, y: 128, width: 26, height: 36))
    c.fillEllipse(in: CGRect(x: 148, y: 128, width: 26, height: 36))
    c.setStrokeColor(line.cgColor); c.setLineWidth(16)
    switch mood {
    case .happy:
        c.addArc(center: CGPoint(x: 128, y: 112), radius: 52, startAngle: .pi * 1.15, endAngle: .pi * 1.85, clockwise: false)
    case .sad:
        c.addArc(center: CGPoint(x: 128, y: 48), radius: 52, startAngle: .pi * 0.2, endAngle: .pi * 0.8, clockwise: false)
    case .angry:
        c.addArc(center: CGPoint(x: 128, y: 40), radius: 56, startAngle: .pi * 0.22, endAngle: .pi * 0.78, clockwise: false)
        c.strokePath()
        c.setLineWidth(14) // brows drawn down toward the middle
        c.move(to: CGPoint(x: 70, y: 186)); c.addLine(to: CGPoint(x: 114, y: 166))
        c.move(to: CGPoint(x: 186, y: 186)); c.addLine(to: CGPoint(x: 142, y: 166))
    }
    c.strokePath()
}

let icons: [(String, (CGContext) -> Void)] = [
    ("food_yes",    { leaf($0, fill: NSColor(calibratedRed: 0.36, green: 0.78, blue: 0.30, alpha: 1), vein: NSColor(calibratedRed: 0.16, green: 0.45, blue: 0.14, alpha: 1), crossed: false) }),
    ("food_no",     { leaf($0, fill: NSColor(calibratedWhite: 0.62, alpha: 1), vein: NSColor(calibratedWhite: 0.38, alpha: 1), crossed: true) }),
    ("upkeep_free", { face($0, fill: NSColor(calibratedRed: 1.0, green: 0.84, blue: 0.22, alpha: 1), mood: .happy) }),
    ("upkeep_half", { face($0, fill: NSColor(calibratedRed: 0.98, green: 0.52, blue: 0.18, alpha: 1), mood: .sad) }),
    ("upkeep_full", { face($0, fill: NSColor(calibratedWhite: 0.13, alpha: 1), mood: .angry) }),
]
var reps: [NSBitmapImageRep] = []
for (name, draw) in icons {
    let rep = render(draw)
    reps.append(rep)
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/\(name).png"))
}
// the atlas: the leaves on the top row, the faces below
let atlas = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(3 * S), pixelsHigh: Int(2 * S), bitsPerSample: 8, samplesPerPixel: 4,
                             hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: atlas)
NSGraphicsContext.current!.cgContext.clear(CGRect(x: 0, y: 0, width: 3 * S, height: 2 * S))
for (i, rep) in reps.enumerated() {
    let col = i < 2 ? i : i - 2, top = i < 2
    rep.draw(in: NSRect(x: CGFloat(col) * S, y: top ? S : 0, width: S, height: S))
}
NSGraphicsContext.restoreGraphicsState()
try! atlas.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/status_atlas.png"))
print("wrote \(icons.count) icons and status_atlas.png to \(out)")
