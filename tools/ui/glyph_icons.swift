// glyph_icons.swift <out dir>
// The EP and HP symbols and the numbers the Center map filter writes on the tiles (World/MapGlyphs.cs):
//   dna.png         a DNA double helix: the symbol for EP        (the legend)
//   hp.png          a red heart: the symbol for HP               (the legend)
//   glyph_atlas.png the characters 0–9 + % E P H and the two symbols, 4 columns × 5 rows of 128 px cells, from the top left
//                   (0–9, +, %, DNA, heart, E, P, H: MapGlyphs)
// Every glyph has a dark outline so it reads on any ground. The heart is drawn, not the emoji.
// Run: swift tools/ui/glyph_icons.swift Assets/Resources/UI/Icons
import AppKit

let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "."
let S: CGFloat = 256
let ink = NSColor(calibratedRed: 0.08, green: 0.09, blue: 0.08, alpha: 0.95)

func bitmap(_ w: Int, _ h: Int) -> NSBitmapImageRep {
    NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4,
                     hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
}

func render(_ w: Int, _ h: Int, _ draw: (CGContext) -> Void) -> NSBitmapImageRep {
    let rep = bitmap(w, h)
    NSGraphicsContext.saveGraphicsState()
    let g = NSGraphicsContext(bitmapImageRep: rep)!
    NSGraphicsContext.current = g
    g.cgContext.clear(CGRect(x: 0, y: 0, width: w, height: h))
    g.cgContext.setLineCap(.round); g.cgContext.setLineJoin(.round)
    draw(g.cgContext)
    NSGraphicsContext.restoreGraphicsState()
    return rep
}

// A heart: two lobes and a point
func heartPath() -> CGMutablePath {
    let p = CGMutablePath()
    p.move(to: CGPoint(x: 128, y: 36))
    p.addCurve(to: CGPoint(x: 26, y: 156), control1: CGPoint(x: 70, y: 84), control2: CGPoint(x: 26, y: 112))
    p.addCurve(to: CGPoint(x: 128, y: 178), control1: CGPoint(x: 26, y: 214), control2: CGPoint(x: 104, y: 232))
    p.addCurve(to: CGPoint(x: 230, y: 156), control1: CGPoint(x: 152, y: 232), control2: CGPoint(x: 230, y: 214))
    p.addCurve(to: CGPoint(x: 128, y: 36), control1: CGPoint(x: 230, y: 112), control2: CGPoint(x: 186, y: 84))
    p.closeSubpath()
    return p
}

func heart(_ c: CGContext) {
    let p = heartPath()
    c.addPath(p); c.setStrokeColor(ink.cgColor); c.setLineWidth(22); c.strokePath()
    c.addPath(p); c.setFillColor(NSColor(calibratedRed: 0.90, green: 0.16, blue: 0.22, alpha: 1).cgColor); c.fillPath()
    c.setStrokeColor(NSColor(calibratedRed: 1.0, green: 0.62, blue: 0.64, alpha: 0.9).cgColor); c.setLineWidth(12) // a highlight on the left lobe
    c.addArc(center: CGPoint(x: 82, y: 158), radius: 34, startAngle: .pi * 0.62, endAngle: .pi * 0.98, clockwise: false)
    c.strokePath()
}

// A DNA double helix standing upright: two strands crossing, with rungs between
func dna(_ c: CGContext) {
    let steps = 40
    func strand(_ phase: CGFloat) -> [CGPoint] {
        (0...steps).map { i in
            let t = CGFloat(i) / CGFloat(steps)
            return CGPoint(x: 128 + 62 * sin(t * 2 * .pi * 1.5 + phase), y: 22 + 212 * t)
        }
    }
    let a = strand(0), b = strand(.pi)
    func stroke(_ pts: [CGPoint], _ color: NSColor, _ width: CGFloat) {
        c.setStrokeColor(color.cgColor); c.setLineWidth(width)
        c.move(to: pts[0]); for q in pts.dropFirst() { c.addLine(to: q) }
        c.strokePath()
    }
    let rungs = [3, 7, 10, 14, 17, 21, 24, 28, 31, 35, 38]
    for pass in 0..<2 { // the outline under everything, then the colours
        let wide = pass == 0
        c.setStrokeColor((wide ? ink : NSColor(calibratedRed: 0.85, green: 0.92, blue: 0.95, alpha: 1)).cgColor)
        c.setLineWidth(wide ? 20 : 9)
        for i in rungs { c.move(to: a[i]); c.addLine(to: b[i]); c.strokePath() }
        if wide { stroke(a, ink, 32); stroke(b, ink, 32) }
    }
    stroke(a, NSColor(calibratedRed: 0.20, green: 0.62, blue: 0.95, alpha: 1), 20)
    stroke(b, NSColor(calibratedRed: 0.20, green: 0.85, blue: 0.62, alpha: 1), 20)
}

let heartRep = render(Int(S), Int(S), heart)
let dnaRep = render(Int(S), Int(S), dna)
try! dnaRep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/dna.png"))
try! heartRep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/hp.png"))

// the atlas
let cell: CGFloat = 128
let atlas = bitmap(Int(4 * cell), Int(5 * cell))
NSGraphicsContext.saveGraphicsState()
let g = NSGraphicsContext(bitmapImageRep: atlas)!
NSGraphicsContext.current = g
g.cgContext.clear(CGRect(x: 0, y: 0, width: 4 * cell, height: 5 * cell))
let chars = Array("0123456789+%EPH")
let cells = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14, 15, 16] // each one's cell in the atlas
let font = NSFont.systemFont(ofSize: 100, weight: .heavy)
for (i, ch) in chars.enumerated() {
    // the outline first (stroke only), then the white fill over it: no stroke artefacts where the strokes overlap
    let line = NSAttributedString(string: String(ch), attributes: [.font: font, .foregroundColor: ink, .strokeColor: ink, .strokeWidth: 14])
    let str = NSAttributedString(string: String(ch), attributes: [.font: font, .foregroundColor: NSColor.white])
    let size = str.size()
    let col = CGFloat(cells[i] % 4), row = CGFloat(cells[i] / 4)
    // the character, squeezed to the width its quad has (MapGlyphs.WidthOf) if it is wider
    let want: CGFloat = ch == "%" ? 0.8 : ch == "+" || ch == "E" || ch == "P" || ch == "H" ? 0.6 : 0.55
    let scale = min(1, want * cell / size.width)
    let ctx = g.cgContext
    ctx.saveGState()
    ctx.translateBy(x: col * cell + cell / 2, y: (4 - row) * cell + cell / 2)
    ctx.scaleBy(x: scale, y: 1)
    line.draw(at: NSPoint(x: -size.width / 2, y: -size.height / 2))
    str.draw(at: NSPoint(x: -size.width / 2, y: -size.height / 2))
    ctx.restoreGState()
}
heartRep.draw(in: NSRect(x: 1 * cell, y: 1 * cell, width: cell, height: cell).insetBy(dx: 4, dy: 4)) // cell 13: row 3, column 1
dnaRep.draw(in: NSRect(x: 0 * cell, y: 1 * cell, width: cell, height: cell).insetBy(dx: 4, dy: 4))   // cell 12: row 3, column 0
NSGraphicsContext.restoreGraphicsState()
try! atlas.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(out)/glyph_atlas.png"))
print("wrote dna.png, hp.png and glyph_atlas.png to \(out)")
