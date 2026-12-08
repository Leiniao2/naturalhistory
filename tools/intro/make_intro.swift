// Assemble the intro cinematic: clips in order + voiceover lines + ducked ambient sound + optional music,
// burned-in subtitles, a fade to black and an end card with the game logo. Also writes <output>.en.srt.
// Usage: swift tools/intro/make_intro.swift <clips dir> <voiceover dir> <output.mp4>
//            [music=<file.m4a>] [logo=<transparent.png>] [subs=<subtitles.json>|none]
// Without logo= the end card shows the title as text (placeholder until the logo exists).
import AVFoundation
import AppKit

let args = CommandLine.arguments
guard args.count >= 4 else { print("usage: make_intro.swift <clips dir> <vo dir> <out.mp4> [music=…] [logo=…] [subs=…|none]"); exit(1) }
let clipsDir = URL(fileURLWithPath: args[1]), voDir = URL(fileURLWithPath: args[2])
let outURL = URL(fileURLWithPath: args[3])
var opts: [String: String] = [:]
for a in args.dropFirst(4) {
    if let eq = a.firstIndex(of: "=") { opts[String(a[..<eq])] = String(a[a.index(after: eq)...]) } else { opts["music"] = a }
}
let scriptDir = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
let subsPath = opts["subs"] ?? scriptDir.appendingPathComponent("subtitles_en.json").path

// Clip files in order, and which voiceover line starts how many seconds into which clip.
// T1–T5 are bridge shots generated with both a first frame (the previous clip's frame at 7.96 s) and a
// last frame (the next era's style frame), so every junction is one continuous take. T5 starts on the
// Jurassic style frame, so it replaces the old 06b_Jurassic_J2.
let clips = ["01_Prologue_P1-P2", "T1_prologue_to_cambrian", "02_Cambrian_C1-C2", "T2_cambrian_to_ordovician",
             "03_Ordovician-Silurian_O1-O2", "T3_ordovician_to_devonian", "04_Devonian_D1-D2",
             "T4_devonian_to_carboniferous", "05_Carboniferous-Permian_K1-K3_v2", "06a_Triassic_J1",
             "T5_jurassic_to_cretaceous", "07_Cretaceous_R1-R2",
             "08a_Cenozoic_Q1", "08b_IceAge_Q2-Q3", "09a_Museum_E1", "09b_Museum_E2-E3"]
let voCues: [(line: String, clip: String, offset: Double)] = [
    ("V1", "01_Prologue_P1-P2", 0.5),                   // runs on into the dive under the sea
    ("V2", "02_Cambrian_C1-C2", 3.0),
    ("V3", "03_Ordovician-Silurian_O1-O2", 5.0),        // "toward the land" as the camera surfaces
    ("V4", "04_Devonian_D1-D2", 4.0),                   // "one bold fish" on the lobe-finned fish
    ("V5", "05_Carboniferous-Permian_K1-K3_v2", 13.0),     // "the world burned" on the eruptions (~19 s)
    ("V6", "06a_Triassic_J1", 1.5),
    ("V7", "07_Cretaceous_R1-R2", 3.0),                 // "until the sky fell" on the fireball
    ("V8", "08b_IceAge_Q2-Q3", 4.5),                    // "passed into the stone" while sinking
    ("V9", "09a_Museum_E1", 3.0),
]
// Seconds cut from the start of a clip (the prologue starts on the volcanic coast, not in orbit).
let trimStart: [String: Double] = ["01_Prologue_P1-P2": 5.9]
// Seconds kept from the start of a clip: the bridge that follows begins on the frame at 7.96 s.
let keepUntil: [String: Double] = ["01_Prologue_P1-P2": 7.96, "02_Cambrian_C1-C2": 7.96,
                                   "03_Ordovician-Silurian_O1-O2": 7.96, "04_Devonian_D1-D2": 7.96,
                                   "09b_Museum_E2-E3": 12.0]   // the museum ends ~4 s after the last line
// Ending: the museum fades to black over its last `fadeToBlack` seconds; the logo fades in from
// `logoIn` seconds before the video ends and holds on black for `endCard` seconds after it.
let fadeToBlack = 3.0, logoIn = 1.5, endCard = 7.0
// A clip's ambient sound can be replaced by <clip>.ambient.m4a next to it (e.g. birdsong filtered out:
// there were no birds in the Carboniferous).
let ambient: Float = 0.30, ambientUnderVO: Float = 0.12, ramp = 0.6
let music: Float = 0.45, musicUnderVO: Float = 0.22, musicFadeIn = 2.0, musicFadeOut = 5.0

func load(_ url: URL) async throws -> (AVURLAsset, CMTime) {
    let a = AVURLAsset(url: url); return (a, try await a.load(.duration))
}

let comp = AVMutableComposition()
let vTrack = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
let ambTrack = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
let voTrack = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!

var clipStart: [String: CMTime] = [:]
var cursor = CMTime.zero
for name in clips {
    let (asset, full) = try await load(clipsDir.appendingPathComponent(name + ".mp4"))
    let skip = CMTime(seconds: trimStart[name] ?? 0, preferredTimescale: 600)
    let end = keepUntil[name].map { CMTime(seconds: $0, preferredTimescale: 600) } ?? full
    let dur = end - skip
    let range = CMTimeRange(start: skip, duration: dur)
    if let v = try await asset.loadTracks(withMediaType: .video).first {
        try vTrack.insertTimeRange(range, of: v, at: cursor)
        if cursor == .zero { vTrack.preferredTransform = try await v.load(.preferredTransform) }
    }
    let override = clipsDir.appendingPathComponent(name + ".ambient.m4a")
    let ambAsset = FileManager.default.fileExists(atPath: override.path) ? AVURLAsset(url: override) : asset
    if let a = try await ambAsset.loadTracks(withMediaType: .audio).first {
        try ambTrack.insertTimeRange(range, of: a, at: cursor)
    }
    clipStart[name] = cursor
    print(String(format: "%-34@ %6.2f s  at %6.2f", name as NSString, dur.seconds, cursor.seconds))
    cursor = cursor + dur
}
let videoEnd = cursor
try vTrack.insertEmptyTimeRange(CMTimeRange(start: videoEnd, duration: CMTime(seconds: endCard, preferredTimescale: 600)))
let total = videoEnd + CMTime(seconds: endCard, preferredTimescale: 600)

var voRanges: [CMTimeRange] = []
var voStart: [String: Double] = [:]
for cue in voCues {
    let (asset, dur) = try await load(voDir.appendingPathComponent(cue.line + ".wav"))
    let at = clipStart[cue.clip]! + CMTime(seconds: cue.offset, preferredTimescale: 600)
    let a = try await asset.loadTracks(withMediaType: .audio).first!
    try voTrack.insertTimeRange(CMTimeRange(start: .zero, duration: dur), of: a, at: at)
    voRanges.append(CMTimeRange(start: at, duration: dur))
    voStart[cue.line] = at.seconds
    print(String(format: "%@ %5.1f s  at %6.2f → %6.2f", cue.line, dur.seconds, at.seconds, (at + dur).seconds))
}

// Volume envelope: `base`, dipping to `under` while a voiceover line plays; optional fade-in from
// silence at the start and fade-out at `end`. AVFoundation throws on overlapping ramps, so each
// ramp starts no earlier than the previous one ended.
let r = CMTime(seconds: ramp, preferredTimescale: 600)
func envelope(_ p: AVMutableAudioMixInputParameters, base: Float, under: Float, fadeIn: Double?, end: CMTime?) {
    var t = CMTime.zero, level: Float = fadeIn == nil ? base : 0
    p.setVolume(level, at: .zero)
    func rampTo(_ v: Float, from start: CMTime, to stop: CMTime) {
        let s = CMTimeMaximum(start, t)
        if stop > s { p.setVolumeRamp(fromStartVolume: level, toEndVolume: v, timeRange: CMTimeRange(start: s, end: stop)) }
        else { p.setVolume(v, at: stop) }
        level = v; t = CMTimeMaximum(stop, t)
    }
    if let f = fadeIn {
        let target = voRanges.first.map { $0.start.seconds < f + ramp ? under : base } ?? base
        rampTo(target, from: .zero, to: CMTime(seconds: min(f, voRanges.first?.start.seconds ?? f), preferredTimescale: 600))
    }
    for vr in voRanges {
        rampTo(under, from: vr.start - r, to: vr.start)
        if let e = end, vr.end + r >= e - CMTime(seconds: 5, preferredTimescale: 600) { continue }
        rampTo(base, from: vr.end, to: vr.end + r)
    }
    if let e = end { rampTo(0, from: e - CMTime(seconds: musicFadeOut, preferredTimescale: 600), to: e) }
}
let ambParams = AVMutableAudioMixInputParameters(track: ambTrack)
envelope(ambParams, base: ambient, under: ambientUnderVO, fadeIn: nil, end: videoEnd)
var extra: [AVMutableAudioMixInputParameters] = []
if let musicPath = opts["music"] {
    let (asset, dur) = try await load(URL(fileURLWithPath: musicPath))
    let mTrack = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
    let len = CMTimeMinimum(dur, total)
    try mTrack.insertTimeRange(CMTimeRange(start: .zero, duration: len),
                               of: try await asset.loadTracks(withMediaType: .audio).first!, at: .zero)
    let mp = AVMutableAudioMixInputParameters(track: mTrack)
    envelope(mp, base: music, under: musicUnderVO, fadeIn: musicFadeIn, end: len)
    extra.append(mp)
    print("music:", musicPath, String(format: "%.1f s", dur.seconds))
}
let voParams = AVMutableAudioMixInputParameters(track: voTrack)
voParams.setVolume(1.0, at: .zero)
let mix = AVMutableAudioMix(); mix.inputParameters = [ambParams, voParams] + extra

// ---- Picture: subtitles, fade to black, end card (Core Animation over the video) ----
let firstV = try await AVURLAsset(url: clipsDir.appendingPathComponent(clips[0] + ".mp4")).loadTracks(withMediaType: .video).first!
let size = try await firstV.load(.naturalSize)
let fps = try await firstV.load(.nominalFrameRate)
let vc = AVMutableVideoComposition()
vc.renderSize = size; vc.frameDuration = CMTime(value: 1, timescale: CMTimeScale(fps.rounded()))
let ins = AVMutableVideoCompositionInstruction()
ins.timeRange = CMTimeRange(start: .zero, duration: total); ins.backgroundColor = NSColor.black.cgColor
ins.layerInstructions = [AVMutableVideoCompositionLayerInstruction(assetTrack: vTrack)]
vc.instructions = [ins]
let parent = CALayer(), videoLayer = CALayer()
parent.frame = CGRect(origin: .zero, size: size); videoLayer.frame = parent.frame; parent.addSublayer(videoLayer)

// Opacity 0 → 1 → 0 between `from` and `to` (hold at 1 when `hold` is set).
func fade(_ l: CALayer, from: Double, to: Double, inDur: Double, outDur: Double, hold: Bool = false) {
    l.opacity = 0
    let d = to - from, a = CAKeyframeAnimation(keyPath: "opacity")
    a.values = hold ? [0, 1, 1] : [0, 1, 1, 0]
    a.keyTimes = (hold ? [0, inDur / d, 1] : [0, inDur / d, 1 - outDur / d, 1]).map { NSNumber(value: $0) }
    a.beginTime = from <= 0 ? AVCoreAnimationBeginTimeAtZero : from
    a.duration = d; a.isRemovedOnCompletion = false; a.fillMode = .forwards
    l.add(a, forKey: nil)
}

// CATextLayer does not render in an offline export, so text is drawn into a bitmap and shown as an image layer.
func textLayer(_ str: NSAttributedString, width: CGFloat, shadow: Bool) -> CALayer {
    let pad: CGFloat = 12
    let b = str.boundingRect(with: CGSize(width: width, height: 2000), options: [.usesLineFragmentOrigin])
    let w = width + pad * 2, h = ceil(b.height) + pad * 2, scale: CGFloat = 2
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(w * scale), pixelsHigh: Int(h * scale),
                               bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                               colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    rep.size = NSSize(width: w, height: h)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    if shadow {
        let sh = NSShadow(); sh.shadowColor = NSColor(white: 0, alpha: 0.9); sh.shadowBlurRadius = 5
        sh.shadowOffset = NSSize(width: 0, height: -1); sh.set()
    }
    str.draw(with: NSRect(x: pad, y: pad, width: width, height: ceil(b.height)), options: [.usesLineFragmentOrigin])
    NSGraphicsContext.restoreGraphicsState()
    let l = CALayer(); l.contents = rep.cgImage; l.frame = CGRect(x: 0, y: 0, width: w, height: h)
    return l
}

struct Sub: Decodable { let line: String; let text: String; let start: Double; let end: Double }
var srt = ""
if subsPath != "none" {
    let subs = try JSONDecoder().decode([Sub].self, from: Data(contentsOf: URL(fileURLWithPath: subsPath)))
    let timed = subs.map { s in (s, voStart[s.line]! + s.start - 0.1, voStart[s.line]! + s.end + 0.5) }
    let font = NSFont.systemFont(ofSize: size.height * 0.042, weight: .medium)
    let para = NSMutableParagraphStyle(); para.alignment = .center
    let maxW = size.width * 0.8
    func srtTime(_ t: Double) -> String {
        let ms = Int((t * 1000).rounded())
        return String(format: "%02d:%02d:%02d,%03d", ms / 3_600_000, ms / 60_000 % 60, ms / 1000 % 60, ms % 1000)
    }
    for (i, (s, start, rawEnd)) in timed.enumerated() {
        let end = i + 1 < timed.count ? min(rawEnd, timed[i + 1].1 - 0.05) : rawEnd
        let str = NSAttributedString(string: s.text, attributes: [.font: font, .foregroundColor: NSColor.white, .paragraphStyle: para])
        let t = textLayer(str, width: maxW, shadow: true)
        t.frame.origin = CGPoint(x: (size.width - t.frame.width) / 2, y: size.height * 0.05)
        fade(t, from: start, to: end, inDur: 0.15, outDur: 0.15)
        parent.addSublayer(t)
        srt += "\(i + 1)\n\(srtTime(start)) --> \(srtTime(end))\n\(s.text)\n\n"
    }
    print("subtitles:", subs.count, "from", subsPath)
}

let black = CALayer(); black.frame = parent.frame; black.backgroundColor = NSColor.black.cgColor
fade(black, from: videoEnd.seconds - fadeToBlack, to: total.seconds, inDur: fadeToBlack, outDur: 0, hold: true)
parent.addSublayer(black)

let logoLayer: CALayer
if let logoPath = opts["logo"], let img = NSImage(contentsOfFile: logoPath) {
    var r = CGRect(origin: .zero, size: img.size)
    let cg = img.cgImage(forProposedRect: &r, context: nil, hints: nil)!
    let w = size.width * 0.5, h = w * CGFloat(cg.height) / CGFloat(cg.width)
    logoLayer = CALayer(); logoLayer.contents = cg; logoLayer.contentsGravity = .resizeAspect
    logoLayer.frame = CGRect(x: (size.width - w) / 2, y: (size.height - h) / 2, width: w, height: h)
    print("logo:", logoPath)
} else {
    let f = NSFont(name: "Didot", size: size.height * 0.1) ?? NSFont.systemFont(ofSize: size.height * 0.1)
    let para = NSMutableParagraphStyle(); para.alignment = .center
    logoLayer = textLayer(NSAttributedString(string: "NATURAL HISTORY", attributes: [.font: f, .kern: size.height * 0.012,
                          .foregroundColor: NSColor(white: 0.95, alpha: 1), .paragraphStyle: para]), width: size.width * 0.9, shadow: false)
    logoLayer.frame.origin = CGPoint(x: (size.width - logoLayer.frame.width) / 2, y: (size.height - logoLayer.frame.height) / 2)
    print("logo: placeholder text (pass logo=<png> for the real logo)")
}
fade(logoLayer, from: videoEnd.seconds - logoIn, to: total.seconds, inDur: 2.0, outDur: 1.2)
parent.addSublayer(logoLayer)
vc.animationTool = AVVideoCompositionCoreAnimationTool(postProcessingAsVideoLayer: videoLayer, in: parent)

try? FileManager.default.removeItem(at: outURL)
let export = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetHighestQuality)!
export.outputURL = outURL; export.outputFileType = .mp4; export.audioMix = mix; export.videoComposition = vc
await export.export()
if export.status == .completed {
    if !srt.isEmpty {
        let srtURL = outURL.deletingPathExtension().appendingPathExtension("en.srt")
        try srt.write(to: srtURL, atomically: true, encoding: .utf8); print("srt:", srtURL.path)
    }
    print(String(format: "OK %@  (%.1f s)", outURL.path, total.seconds))
} else {
    print("FAILED", export.status.rawValue, export.error?.localizedDescription ?? ""); exit(1)
}
