// Contact sheet of a video's frames at given times.
// Usage: swift tools/intro/frames.swift <video> <out.jpg> <t1> <t2> ...   (negative t = from the end)
import AVFoundation
import AppKit

let args = CommandLine.arguments
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
let dur = try await asset.load(.duration).seconds
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = .zero; gen.requestedTimeToleranceAfter = .zero
gen.maximumSize = CGSize(width: 480, height: 270)
let times = args.dropFirst(3).map { Double($0)! }.map { $0 < 0 ? max(0, dur + $0) : min($0, dur - 0.04) }
let W = 480, H = 270, cols = min(4, times.count), rows = (times.count + cols - 1) / cols
let img = NSImage(size: NSSize(width: W * cols, height: H * rows))
img.lockFocus()
NSColor.black.setFill(); NSRect(x: 0, y: 0, width: W * cols, height: H * rows).fill()
for (i, t) in times.enumerated() {
    let (cg, _) = try await gen.image(at: CMTime(seconds: t, preferredTimescale: 600))
    let x = (i % cols) * W, y = (rows - 1 - i / cols) * H
    NSImage(cgImage: cg, size: NSSize(width: W, height: H)).draw(in: NSRect(x: x, y: y, width: W, height: H))
    (String(format: "%.2fs", t) as NSString).draw(at: NSPoint(x: x + 8, y: y + H - 26),
        withAttributes: [.font: NSFont.boldSystemFont(ofSize: 18), .foregroundColor: NSColor.yellow])
}
img.unlockFocus()
let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
try rep.representation(using: .jpeg, properties: [.compressionFactor: 0.8])!.write(to: URL(fileURLWithPath: args[2]))
print("ok", args[2], String(format: "%.2f s", dur))
