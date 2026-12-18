// Assemble the intro cinematic: clips in order + voiceover lines + ducked ambient sound + optional music,
// burned-in subtitles, a fade to black and an end card with the game logo. Also writes <output>.en.srt.
// Usage: swift tools/intro/make_intro.swift <clips dir> <voiceover dir> <output.mp4>
//            [music=<file.m4a>] [logo=<transparent.png>] [subs=<subtitles.json>|none] [voice=game]
// voice=game: the film for the game, with no voice and no subtitles in it. The game speaks the lines
// itself in the player's language (UI/IntroVideo): Assets/Resources/Voice/Intro/<language>/V1–V9 (made by
// tools/intro/make_voice.py), subtitles from tools/intro/lines.json. The music and ambience still dip
// where the lines fall, for as long as the longest language takes, and <output>.cues.json says when each
// line starts, in English and in each language on its own clock (a longer translation pushes back only
// its own next line); copy it next to the film (StreamingAssets/Intro/intro.cues.json).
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
let voiceInGame = opts["voice"] == "game"
let subsPath = voiceInGame ? "none" : opts["subs"] ?? scriptDir.appendingPathComponent("subtitles_en.json").path
// voice=game: every language's lines, to dip the sound for the longest of each
let gameVoiceDir = scriptDir.deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("Assets/Resources/Voice/Intro")

// Clip files in order, and which voiceover line starts how many seconds into which clip.
// T1–T5 are bridge shots generated with both a first frame (the previous clip's frame at 7.96 s) and a
// last frame (the next era's style frame), so every junction is one continuous take. T5 starts on the
// Jurassic style frame, so it replaces the old 06b_Jurassic_J2.
let allClips = ["01_Prologue_P1", "T1_prologue_to_cambrian", "02_Cambrian_C7",
             "03_Ordovician_O1_eurypterid", "T3_ordovician_to_devonian", "04_Devonian_D1",
             "T4_devonian_to_carboniferous", "05_Carboniferous-Permian_K1-K3_v2", "05b_Permian_ash", "06a_Triassic_J1",
             "T5_jurassic_to_cretaceous", "07_Cretaceous_R1-R2_v2",
             "08a_Cenozoic_Q1", "08b_IceAge_Q2-Q3", "09_Museum_M5"]
// A clip not made yet is left out (with a warning), so the rest can still be previewed.
let clips = allClips.filter { c in
    let ok = FileManager.default.fileExists(atPath: clipsDir.appendingPathComponent(c + ".mp4").path)
    if !ok { print("   MISSING \(c).mp4 — left out") }
    return ok
}
let voCues: [(line: String, clip: String, offset: Double)] = [
    ("V1", "01_Prologue_P1", 0.2),                      // runs on into the dive under the sea
    ("V2", "03_Ordovician_O1_eurypterid", -3.1),        // "To hunt" (4.7 s into the line) as the sea scorpion seizes its prey
    ("V3", "T3_ordovician_to_devonian", 0.7),           // "toward the land" as the camera surfaces (slowed: linger)
    ("V4", "04_Devonian_D1", 5.0),                      // "one bold fish" on the lobe-finned fish (slowed: linger)
    ("V5", "05_Carboniferous-Permian_K1-K3_v2", 13.0),     // "the world burned" on the eruptions (~19 s)
    ("V6", "06a_Triassic_J1", 1.5),
    ("V7", "07_Cretaceous_R1-R2_v2", 5.5),                 // "until the sky fell" on the fireball (~10 s)
    ("V8", "08b_IceAge_Q2-Q3", 4.5),                    // "passed into the stone" while sinking
    ("V9", "09_Museum_M5", -1.2),        // starts under the last of the strata, 0.9 s after V8
]
// Seconds cut from the start of a clip (the prologue starts on the volcanic coast, not in orbit).
var trimStart: [String: Double] = ["01_Prologue_P1": 5.9]
// A clip whose first frame is the previous clip's last frame skips it (1/24 s); one that starts on the
// frame at 7.96 s, which `keepUntil` leaves out of the previous clip, starts at 0.
for c in clips where c.hasPrefix("T") { trimStart[c] = 1.0 / 24 }
trimStart["T1_prologue_to_cambrian"] = 0; trimStart["T4_devonian_to_carboniferous"] = 0
// The takes after the bridges start on the era style frame the bridge ends on.
for c in ["04_Devonian_D1", "05_Carboniferous-Permian_K1-K3_v2", "07_Cretaceous_R1-R2_v2"] { trimStart[c] = 1.0 / 24 }
// T1 is cut at 6.0 s, before its Anomalocaris turns into the spiny one of the Cambrian style frame:
// the Cambrian take starts on that frame, the Anomalocaris swims off unchanged and the nautiloids swim
// in from the left over the same reef; it ends on the frame the sea scorpion take starts from, which
// ends on the frame T3 starts from. They replaced 02_Cambrian_Cnew + 03_Ordovician-Silurian_O1-O2,
// whose reef faded into a crinoid meadow and whose nautiloids turned round to swim tentacles first.
trimStart["02_Cambrian_C7"] = 0   // its first frame is T1 at 6.0 s, the frame after T1's last
trimStart["03_Ordovician_O1_eurypterid"] = 1.0 / 24
// The museum (M5, one 10 s take, 1080p): gloved hands open the box and lift out the mammoth molar, he
// turns and walks to the exhibits with it while the camera pulls back, the box staying on the table.
// The Permian ash take starts on the eruptions' last frame and rolls the ash forward until it fills the
// frame, ending on the Triassic clip's first frame (full ash), which clears into the forest: one
// continuous take, no dissolve, at the clips' own speed (calmEnds). Both clips are cropped to 1920×1048
// and scaled back: the Triassic clip's first second has 16 px letterbox bars, which Flow carried into
// the bridge.
trimStart["05b_Permian_ash"] = 1.0 / 24
trimStart["06a_Triassic_J1"] = 1.0 / 24
// The Cretaceous take starts a little closer in than T5 ends: no dissolve there (it double-exposes the
// T. rex); smooth_joins.py morphs across that join instead.
let longDissolve: [String: Double] = ["08a_Cenozoic_Q1": 0.4,
                                            // the strata end dark but not black: soften the cut into the specimen box
                                            "09_Museum_M5": 0.5]
// The asteroid's white flash: hold the last (white) frame of the Cretaceous clip this long, and cover
// flash, hold and the start of the next clip with a full white layer.
let flashClip = "07_Cretaceous_R1-R2_v2", flashAt = 14.45, whiteHold = 0.0
// Seconds kept from the start of a clip: the bridge that follows begins on the frame at 7.96 s.
let keepUntil: [String: Double] = ["01_Prologue_P1": 7.96, "T1_prologue_to_cambrian": 6.0, "04_Devonian_D1": 7.96]
// Ending: the museum fades to black over its last `fadeToBlack` seconds; the logo fades in from
// `logoIn` seconds before the video ends (over `logoFadeIn` seconds) and holds on black for `endCard`
// seconds after it, fading out over the last `logoFadeOut`.
let fadeToBlack = 3.0, logoIn = 1.0, logoFadeIn = 3.5, logoFadeOut = 2.0, endCard = 10.0
// A clip's ambient sound can be replaced by <clip>.ambient.m4a next to it (e.g. birdsong filtered out:
// there were no birds in the Carboniferous).
let ambient: Float = 0.30, ambientUnderVO: Float = 0.12, ramp = 0.6
let music: Float = 0.45, musicUnderVO: Float = 0.22, musicFadeIn = 2.0, musicFadeOut = 5.0

// Motion per frame: mean absolute luma difference to the previous frame (sampled every 8 px), as (time, diff).
func frameMotion(_ asset: AVURLAsset) async throws -> [(Double, Double)] {
    let track = try await asset.loadTracks(withMediaType: .video).first!
    let reader = try AVAssetReader(asset: asset)
    let out = AVAssetReaderTrackOutput(track: track, outputSettings:
        [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarFullRange])
    reader.add(out); reader.startReading()
    var prev: [UInt8]? = nil, out2: [(Double, Double)] = []
    while let sb = out.copyNextSampleBuffer(), let pb = CMSampleBufferGetImageBuffer(sb) {
        let t = CMSampleBufferGetPresentationTimeStamp(sb).seconds
        CVPixelBufferLockBaseAddress(pb, .readOnly)
        let w = CVPixelBufferGetWidthOfPlane(pb, 0), h = CVPixelBufferGetHeightOfPlane(pb, 0)
        let bpr = CVPixelBufferGetBytesPerRowOfPlane(pb, 0)
        let base = CVPixelBufferGetBaseAddressOfPlane(pb, 0)!.assumingMemoryBound(to: UInt8.self)
        var cur = [UInt8](); cur.reserveCapacity((w / 8) * (h / 8))
        for y in stride(from: 0, to: h, by: 8) { for x in stride(from: 0, to: w, by: 8) { cur.append(base[y * bpr + x]) } }
        CVPixelBufferUnlockBaseAddress(pb, .readOnly)
        if let p = prev {
            var d = 0; for i in 0..<cur.count { d += abs(Int(cur[i]) - Int(p[i])) }
            out2.append((t, Double(d) / Double(cur.count)))
        }
        prev = cur
    }
    return out2
}

// Frames-to-video shots brake to a near standstill as they approach their last frame (and some clips
// start from rest). Find such slow stretches at the head and tail of the used range and speed them up,
// so the camera keeps moving and still lands exactly on the next shot's first frame. Above ~2× the
// frame skipping shows, so the speed-up is capped. Flow extensions also hold the picture for a few
// frames at their seams (a freeze, then a jump): frames that barely differ from the one before are dropped.
// Speed-ups only with the 120 fps interpolated pictures (interp120/): there a factor in halves steps a
// whole number of frames per 60 fps output frame, so the speed changes smoothly. Without them
// (interp=off) every clip plays at its own speed: at 24 fps a speed-up drops frames and reads as a jump.
let interpOn = opts["interp"] != "off"
let slowBelow = 0.5, targetMotion = 0.65, maxSpeedUp = interpOn ? 1.8 : 1.0, frozenBelow = 0.2, rampStep = 0.25,
    maxTailMatch = interpOn ? 2.5 : 1.0, minSlow = 1.0
// Clips whose head/tail are slow on purpose (white flash, museum fade); their 8 s extension seams are still checked.
let calmEnds: Set<String> = ["07_Cretaceous_R1-R2_v2", "05b_Permian_ash", "06a_Triassic_J1", "09_Museum_M5"]
let hurry: [String: [(Double, Double, Double)]] = [:]
// Stretches to play slowed down (source seconds, factor < 1): the museum take is 10 s but the last line
// runs 13 s from 1.2 s before it: from the lift it plays at 0.9 and the line ends as the logo comes in.
// The Cambrian to the Devonian is slowed a little too (0.85–0.9, their heads and tails left to the
// hand-off speed-ups): the four lines there are long in most languages, and this gives them ~3.5 s more.
let linger: [String: [(Double, Double, Double)]] = ["09_Museum_M5": [(3.0, 10.0, 0.9)],
                                                     "02_Cambrian_C7": [(0.5, 7.5, 0.9)],
                                                     "03_Ordovician_O1_eurypterid": [(1.5, 7.25, 0.85)],
                                                     "T3_ordovician_to_devonian": [(0.5, 5.5, 0.85)],
                                                     "04_Devonian_D1": [(0.5, 7.25, 0.85)]]
var lastTailOut = 0.0   // motion of the last half second after retiming, set by `pieces`
// `nextHead`: mean motion of the next clip's first half second. Flow's clips coast to a stop at the end
// while the next one starts at full speed, so the tail is sped up until its motion meets the next head.
func pieces(_ name: String, _ asset: AVURLAsset, from s: Double, to e: Double, nextHead: Double? = nil, prevTail: Double? = nil, canSlow: Bool = false, interpolated: Bool = false) async throws -> [(Double, Double, Double)] {
    let frames = try await frameMotion(asset).filter { $0.0 > s + 0.001 && $0.0 < e - 0.001 }
    var bins: [Double] = [], cnt: [Double] = []
    for (t, d) in frames { let b = Int(t / 0.25); while bins.count <= b { bins.append(0); cnt.append(0) }; bins[b] += d; cnt[b] += 1 }
    bins = zip(bins, cnt).map { $1 > 0 ? $0 / $1 : 0 }
    let lo = Int((s / 0.25).rounded(.up)), hi = min(bins.count, Int(e / 0.25))
    guard hi - lo >= 8 else { return [(s, e, 1)] }
    let used = Array(bins[lo..<hi]), med = used.sorted()[used.count / 2]
    let calm = calmEnds.contains(name)
    var h = 0; while !calm && h < used.count / 3 && used[h] < med * slowBelow { h += 1 }
    var t = used.count; while !calm && t > used.count * 2 / 3 && used[t - 1] < med * slowBelow { t -= 1 }
    // Speed-up wanted per 0.25 s bin, only where the clip slows down: its head, its tail, and before each
    // 8 s extension seam. Each bin gets the factor that brings it back toward the clip's usual motion.
    var want = [Double](repeating: 1, count: used.count)
    func boost(_ i: Int) { want[i] = max(want[i], min(maxSpeedUp, max(1, med * targetMotion / max(used[i], 0.05)))) }
    for i in 0..<h { boost(i) }
    for i in t..<used.count { boost(i) }
    if let pt = prevTail, !calm {   // a head slower than the previous clip's (retimed) tail: first 1 s
        for i in 0..<min(4, used.count) where used[i] < pt {
            want[i] = max(want[i], min(maxSpeedUp, pt / max(used[i], 0.05)))
        }
    }
    if let nh = nextHead, !calm {
        // Last 1.5 s: go half way (in ratio) toward the next head; with interpolated frames the next
        // clip's head eases in from slow motion to meet it (see below).
        for i in max(0, used.count - 6)..<used.count {
            let r = nh / max(used[i], 0.05)
            want[i] = min(maxTailMatch, max(1, canSlow ? r.squareRoot() : r))
        }
    }
    var seam = 8.0
    while seam < e - 1 {
        if seam > s + 1 {
            for i in 0..<used.count {
                let bt = Double(lo + i) * 0.25
                if bt >= seam - 1.0 && bt < seam + 0.5 && used[i] < med * slowBelow { boost(i) }
            }
        }
        seam += 8
    }
    // Frozen bins are cut out below anyway; they must not ask for speed (the ramp would carry it into
    // the moving frames around them).
    // At the end of a clip that hands over to the next one (nextHead), near-still frames are the
    // hand-off itself (an animal settling into the next clip's first pose): they are kept and sped up.
    let handoff = nextHead != nil && !calm ? max(0, used.count - 6) : used.count
    for i in 0..<handoff where used[i] < med * frozenBelow { want[i] = 1 }
    // A sudden change of speed is itself a jolt, so the factor may change by at most `rampStep` per bin:
    // peaks spread into gentle ramps on both sides.
    for i in 1..<want.count { want[i] = max(want[i], want[i - 1] - rampStep) }
    for i in stride(from: want.count - 2, through: 0, by: -1) { want[i] = max(want[i], want[i + 1] - rampStep) }
    // Stretches to hurry through (source seconds): Flow faded the Cambrian reef into the crinoid meadow
    // instead of moving there, so that fade goes by quickly. A short ramp of its own, so the speed-up
    // does not reach back into the shot before it.
    var hw = [Double](repeating: 1, count: used.count)
    for (a, b, f) in hurry[name] ?? [] {
        for i in 0..<used.count where Double(lo + i) * 0.25 >= a && Double(lo + i) * 0.25 < b { hw[i] = max(hw[i], f) }
    }
    for i in 1..<hw.count { hw[i] = max(hw[i], hw[i - 1] - 0.6) }
    for i in stride(from: hw.count - 2, through: 0, by: -1) { hw[i] = max(hw[i], hw[i + 1] - 0.6) }
    for i in 0..<used.count { want[i] = max(want[i], hw[i]) }
    var exact = [Bool](repeating: false, count: used.count)
    for (a, b, f) in linger[name] ?? [] {
        for i in 0..<used.count where Double(lo + i) * 0.25 >= a && Double(lo + i) * 0.25 < b { want[i] = f; exact[i] = true }
    }
    // Ease-in: a head moving faster than the previous clip's tail starts in slow motion and reaches
    // normal speed over about a second. Off (minSlow = 1): RIFE's in-between frames for these clips are
    // not evenly spaced in time (two short steps, two long), so ×0.5 alternates short and long steps.
    if canSlow, let pt = prevTail, !calm, used.count > 6 {
        let s0 = min(1, max(minSlow, pt / max(used[0], 0.05)))
        for i in 0..<6 where want[i] <= 1.001 { want[i] = min(1, s0 + Double(i) * (1 - s0) / 5) }
    }
    let k = max(0, used.count - 2)
    lastTailOut = (k..<used.count).map { used[$0] * want[$0] }.reduce(0, +) / Double(max(1, used.count - k))
    var out: [(Double, Double, Double)] = []
    for i in 0..<used.count {
        let a = i == 0 ? s : Double(lo + i) * 0.25, b = i == used.count - 1 ? e : Double(lo + i + 1) * 0.25
        // With 120 fps pictures and 60 fps output a factor in halves steps a whole number of frames per
        // output frame (×1.5 = 3 frames); quarters (×1.25, ×0.75) alternate 2 and 3 frames, too fine to see
        // at 60 fps, and let the speed change in gentler steps.
        // A `linger` factor is kept as given (e.g. ×0.9: 1.8 frames per output frame, steps of 2,2,2,2,1).
        let f = exact[i] ? want[i] : interpolated ? (want[i] * 4).rounded() / 4 : (want[i] * 20).rounded() / 20
        if let last = out.last, abs(last.2 - f) < 0.001, abs(last.1 - a) < 0.001 { out[out.count - 1].1 = b }
        else { out.append((a, b, f)) }
    }
    // Cut frozen frames out of every piece: a frame shown at time ft that barely differs from the
    // previous one is skipped (its range [ft, ft + 1/fps) is left out).
    let ds = frames.map { $0.1 }.sorted(), frameMed = ds.isEmpty ? 0 : ds[ds.count / 2]
    // Frozen frames go everywhere, the hand-off too: a bridge often ends with a second of nearly still
    // frames (it brakes onto the next clip's first frame) and even sped up they read as a stop; being
    // all but identical to the last frame, leaving them out does not jump.
    let frozen = frames.filter { $0.1 < frameMed * frozenBelow }.map { $0.0 }
    let fd = 1.0 / 24
    var cut: [(Double, Double, Double)] = []
    for (ps, pe, f) in out {
        var a = ps
        for ft in frozen where ft >= ps && ft < pe {
            if ft - a > 0.001 { cut.append((a, ft, f)) }
            a = min(pe, ft + fd)
        }
        if pe - a > 0.001 { cut.append((a, pe, f)) }
    }
    if !frozen.isEmpty { print("   dropped \(frozen.count) frozen frame(s) in \(name) at", frozen.map { String(format: "%.2f", $0) }.joined(separator: " ")) }
    return cut.filter { $0.1 - $0.0 > 0.01 }
}

func load(_ url: URL) async throws -> (AVURLAsset, CMTime) {
    let a = AVURLAsset(url: url); return (a, try await a.load(.duration))
}

let comp = AVMutableComposition()
// Clips alternate between two video (and ambient) tracks so neighbours can overlap: every join is a
// short crossfade. That blends ash into ash or white into white, and it swallows the last, slowest
// frames of a shot (which by then nearly match the next shot's first frame).
let dissolve = CMTime.zero   // exact-frame joins cut straight; only the joins in `longDissolve` blend
let vTracks = (0..<2).map { _ in comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)! }
let ambTracks = (0..<2).map { _ in comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)! }
var spans: [(track: Int, start: CMTime, end: CMTime)] = []
let voTrack = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!

var clipStart: [String: CMTime] = [:]
var placed: [String: [(Double, Double, Double, Double)]] = [:]   // source start, end, speed, output start
func outTime(_ name: String, _ t: Double) -> Double {
    let p = placed[name]!.first { t >= $0.0 && t < $0.1 } ?? placed[name]!.last!
    return p.3 + (t - p.0) / p.2
}
var cursor = CMTime.zero
var keepAlive: [AVURLAsset] = []
// Motion of each clip's first half second (after its trim), for matching the previous clip's tail.
var headMotion: [String: Double] = [:]
for name in clips {
    let file = String(name.split(separator: "#").first!)
    let s0 = trimStart[name] ?? 0
    let fm = try await frameMotion(AVURLAsset(url: clipsDir.appendingPathComponent(file + ".mp4"))).filter { $0.0 > s0 + 0.001 && $0.0 <= s0 + 0.5 }
    headMotion[name] = fm.isEmpty ? nil : fm.map { $0.1 }.reduce(0, +) / Double(fm.count)
}
for (i, name) in clips.enumerated() {
    let vTrack = vTracks[i % 2], ambTrack = ambTracks[i % 2]
    if i > 0 { cursor = cursor - (longDissolve[name].map { CMTime(seconds: $0, preferredTimescale: 600) } ?? dissolve) }
    let file = String(name.split(separator: "#").first!)
    let (asset, full) = try await load(clipsDir.appendingPathComponent(file + ".mp4"))
    let skip = CMTime(seconds: trimStart[name] ?? 0, preferredTimescale: 600)
    let end = keepUntil[name].map { CMTime(seconds: $0, preferredTimescale: 600) } ?? full
    // Picture from the RIFE-interpolated 120 fps copy when there is one (clips/interp120/, made by
    // tools/intro/interpolate.sh): sped-up stretches then sample evenly spaced in-between frames
    // instead of dropping whole frames unevenly. Timing, sound and motion analysis use the original.
    let interp = clipsDir.appendingPathComponent("interp120/" + file + ".mp4")
    let useInterp = opts["interp"] != "off" && FileManager.default.fileExists(atPath: interp.path)
    let picture = useInterp ? AVURLAsset(url: interp) : asset
    keepAlive.append(picture)   // a track does not keep its asset alive, and inserting from a freed one fails
    let v = try await picture.loadTracks(withMediaType: .video).first!
    if i == 0 { let t = try await v.load(.preferredTransform); vTracks.forEach { $0.preferredTransform = t } }
    let override = clipsDir.appendingPathComponent(file + ".ambient.m4a")
    let ambAsset = FileManager.default.fileExists(atPath: override.path) ? AVURLAsset(url: override) : asset
    let a = try await ambAsset.loadTracks(withMediaType: .audio).first
    clipStart[name] = cursor
    let start = cursor
    var notes: [String] = []
    for (ps, pe, f) in try await pieces(name, asset, from: skip.seconds, to: end.seconds,
                                          nextHead: i + 1 < clips.count && (longDissolve[clips[i + 1]] ?? 0) < 0.7 ? headMotion[clips[i + 1]] : nil,
                                          prevTail: i > 0 && (longDissolve[name] ?? 0) < 0.7 ? lastTailOut : nil,
                                          canSlow: useInterp && minSlow < 1, interpolated: useInterp) {
        let src = CMTimeRange(start: CMTime(seconds: ps, preferredTimescale: 600), end: CMTime(seconds: pe, preferredTimescale: 600))
        try vTrack.insertTimeRange(src, of: v, at: cursor)
        if let a { try ambTrack.insertTimeRange(src, of: a, at: cursor) }
        let newDur = CMTime(seconds: (pe - ps) / f, preferredTimescale: 600)
        if abs(f - 1) > 0.01 {
            let placed = CMTimeRange(start: cursor, duration: src.duration)
            vTrack.scaleTimeRange(placed, toDuration: newDur)
            if a != nil { ambTrack.scaleTimeRange(placed, toDuration: newDur) }
            notes.append(String(format: "%.2f–%.2f s ×%.1f", ps, pe, f))
        }
        placed[name, default: []].append((ps, pe, f, cursor.seconds))
        cursor = cursor + (abs(f - 1) > 0.01 ? newDur : src.duration)
    }
    if name == flashClip && whiteHold > 0 {   // freeze the white last frame
        let fr = CMTime(value: 1, timescale: 24)
        let src = CMTimeRange(start: end - fr, duration: fr)
        try vTrack.insertTimeRange(src, of: v, at: cursor)
        let hold = CMTime(seconds: whiteHold, preferredTimescale: 600)
        vTrack.scaleTimeRange(CMTimeRange(start: cursor, duration: fr), toDuration: hold)
        try ambTrack.insertEmptyTimeRange(CMTimeRange(start: cursor, duration: hold))
        cursor = cursor + hold
    }
    spans.append((i % 2, start, cursor))
    if !useInterp && opts["interp"] != "off" { print("   (no interp120 copy for \(file), using the 24 fps original)") }
    print(String(format: "%-34@ %6.2f s  at %6.2f  %@", name as NSString, (cursor - start).seconds, start.seconds,
                 notes.isEmpty ? "" : "sped up " + notes.joined(separator: ", ")))
}
let videoEnd = cursor
try vTracks[spans.last!.track].insertEmptyTimeRange(CMTimeRange(start: videoEnd, duration: CMTime(seconds: endCard, preferredTimescale: 600)))
let total = videoEnd + CMTime(seconds: endCard, preferredTimescale: 600)

var voRanges: [CMTimeRange] = []
var voStart: [String: Double] = [:]
// voice=game: each language's lines fitted to the picture. Every line has an anchor, the subtitle chunk
// that belongs on a moment of the film ("To hunt" on the sea scorpion's strike, "toward the land" as the
// camera surfaces...): it is placed so that chunk starts where the English one does. A line that would
// begin before the same language's previous one has ended (`gap` after it) is made to fit by speeding up
// the previous line and then this one, each at most `maxTempo` (pitch kept, ffmpeg atempo), and only
// then pushed later. The sources are tools/narration/intro_voice/<lang>/V*.mp3 and
// intro_subtitles_raw.json (make_intro_voice.py); the fitted lines go to Assets/Resources/Voice/Intro and
// their subtitles, scaled with them, to Assets/Resources/Data/intro_subtitles.json. The sound dips from the
// first language's start of a line to the last one's end, joined to the dip before when they nearly meet.
let gap = CMTime(seconds: 0.5, preferredTimescale: 600), maxTempo = 1.10
let anchorChunk: [String: Int] = ["V2": 1, "V3": 1, "V4": 1, "V5": 1, "V7": 1, "V8": 1]
let repo = scriptDir.deletingLastPathComponent().deletingLastPathComponent()
let rawVoiceDir = repo.appendingPathComponent("tools/narration/intro_voice")
let rawSubsURL = repo.appendingPathComponent("tools/narration/intro_subtitles_raw.json")
let gameSubsURL = repo.appendingPathComponent("Assets/Resources/Data/intro_subtitles.json")
var rawSubs: [String: [[String: Any]]] = [:]
if voiceInGame, let data = try? Data(contentsOf: rawSubsURL),
   let j = try? JSONSerialization.jsonObject(with: data) as? [String: Any], let ls = j["languages"] as? [[String: Any]] {
    for l in ls { if let lang = l["lang"] as? String, let subs = l["subs"] as? [[String: Any]] { rawSubs[lang] = subs } }
}
func chunkStart(_ lang: String, _ line: String, _ k: Int) -> Double {
    let c = (rawSubs[lang] ?? []).filter { $0["line"] as? String == line }
    return k < c.count ? (c[k]["start"] as? Double ?? 0) : 0
}
let gameLangs = voiceInGame ? ((try? FileManager.default.contentsOfDirectory(atPath: rawVoiceDir.path)) ?? [])
    .filter { FileManager.default.fileExists(atPath: rawVoiceDir.appendingPathComponent("\($0)/V1.mp3").path) }.sorted() : []
var rawDur: [String: [String: Double]] = [:]
for lang in gameLangs { for cue in voCues {
    let f = rawVoiceDir.appendingPathComponent("\(lang)/\(cue.line).mp3")
    if FileManager.default.fileExists(atPath: f.path) { rawDur[lang, default: [:]][cue.line] = try await AVURLAsset(url: f).load(.duration).seconds }
} }
var langStart: [String: [String: Double]] = [:], langTempo: [String: [String: Double]] = [:]
if voiceInGame {
    for lang in gameLangs {
        var prev: String? = nil, prevEnd = -1.0
        for cue in voCues {
            guard let d = rawDur[lang]?[cue.line] else { continue }
            let k = anchorChunk[cue.line] ?? 0
            let planned = (clipStart[cue.clip]! + CMTime(seconds: cue.offset, preferredTimescale: 600)).seconds + chunkStart("en", cue.line, k)
            let cs = chunkStart(lang, cue.line, k)
            var t = 1.0, at = planned - cs
            if at < prevEnd + gap.seconds, let p = prev, let ps = langStart[lang]?[p], let pd = rawDur[lang]?[p] {
                // the previous line a little faster, so it ends sooner
                let need = prevEnd + gap.seconds - at, now = pd / langTempo[lang]![p]!
                let pt = min(maxTempo, pd / max(0.1, now - need))
                langTempo[lang]![p] = max(langTempo[lang]![p]!, pt)
                prevEnd = ps + pd / langTempo[lang]![p]!
            }
            if at < prevEnd + gap.seconds {   // this one faster: its anchor comes sooner after its start
                t = min(maxTempo, max(1, cs / max(0.01, planned - prevEnd - gap.seconds)))
                at = planned - cs / t
            }
            if at < prevEnd + gap.seconds { at = prevEnd + gap.seconds }
            langStart[lang, default: [:]][cue.line] = at
            langTempo[lang, default: [:]][cue.line] = t
            prevEnd = at + d / t; prev = cue.line
        }
    }
    // the fitted voices and their subtitles for the game
    var subsOut: [[String: Any]] = []
    for lang in gameLangs {
        let dir = gameVoiceDir.appendingPathComponent(lang)
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        for cue in voCues {
            guard let t = langTempo[lang]?[cue.line] else { continue }
            let src = rawVoiceDir.appendingPathComponent("\(lang)/\(cue.line).mp3"), dst = dir.appendingPathComponent("\(cue.line).mp3")
            let p = Process()
            p.executableURL = URL(fileURLWithPath: "/usr/bin/env")
            p.arguments = t > 1.0005 ? ["ffmpeg", "-loglevel", "error", "-y", "-i", src.path, "-filter:a", String(format: "atempo=%.4f", t), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k", dst.path]
                                     : ["cp", src.path, dst.path]
            try p.run(); p.waitUntilExit()
        }
        let subs = (rawSubs[lang] ?? []).map { s -> [String: Any] in
            let t = langTempo[lang]?[s["line"] as? String ?? ""] ?? 1
            var o = s
            o["start"] = ((s["start"] as? Double ?? 0) / t * 100).rounded() / 100
            o["end"] = ((s["end"] as? Double ?? 0) / t * 100).rounded() / 100
            return o
        }
        subsOut.append(["lang": lang, "subs": subs])
    }
    let order = ["en", "zh", "ja", "ko", "fr", "it", "es", "pt", "ru", "de"]
    subsOut.sort { (order.firstIndex(of: $0["lang"] as! String) ?? 99) < (order.firstIndex(of: $1["lang"] as! String) ?? 99) }
    let sj = try JSONSerialization.data(withJSONObject: ["languages": subsOut], options: [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes])
    try sj.write(to: gameSubsURL)
}
for cue in voCues where voiceInGame {
    var lo = Double.infinity, hi = 0.0, notes: [String] = []
    let k = anchorChunk[cue.line] ?? 0
    let planned = (clipStart[cue.clip]! + CMTime(seconds: cue.offset, preferredTimescale: 600)).seconds + chunkStart("en", cue.line, k)
    for lang in gameLangs {
        guard let at = langStart[lang]?[cue.line], let d = rawDur[lang]?[cue.line], let t = langTempo[lang]?[cue.line] else { continue }
        lo = min(lo, at); hi = max(hi, at + d / t)
        let late = at + chunkStart(lang, cue.line, k) / t - planned
        if t > 1.0005 || abs(late) > 0.05 { notes.append(String(format: "%@%@%@", lang, t > 1.0005 ? String(format: " ×%.2f", t) : "", abs(late) > 0.05 ? String(format: " %+.1f s", late) : "")) }
    }
    let lo2 = CMTime(seconds: lo, preferredTimescale: 600), hi2 = CMTime(seconds: hi, preferredTimescale: 600)
    if let last = voRanges.last, lo2 < last.end + CMTime(seconds: 2 * ramp, preferredTimescale: 600) {
        voRanges[voRanges.count - 1] = CMTimeRange(start: last.start, end: CMTimeMaximum(hi2, last.end))
    } else {
        voRanges.append(CMTimeRange(start: lo2, end: hi2))
    }
    voStart[cue.line] = langStart["en"]?[cue.line] ?? lo
    print(String(format: "%@ anchor at %6.2f, spoken %6.2f → %6.2f in all languages%@", cue.line, planned, lo, hi,
                 notes.isEmpty ? "" : "  (" + notes.joined(separator: ", ") + ")"))
}
for cue in voCues where !voiceInGame {
    let (asset, dur) = try await load(voDir.appendingPathComponent(cue.line + ".wav"))
    var at = clipStart[cue.clip]! + CMTime(seconds: cue.offset, preferredTimescale: 600)
    if let last = voRanges.last, at < last.end + CMTime(seconds: 0.6, preferredTimescale: 600) {
        at = last.end + CMTime(seconds: 0.6, preferredTimescale: 600)   // retiming shortened the clips before it
    }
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
let ambParams = ambTracks.map { t -> AVMutableAudioMixInputParameters in
    let p = AVMutableAudioMixInputParameters(track: t)
    envelope(p, base: ambient, under: ambientUnderVO, fadeIn: nil, end: videoEnd); return p
}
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
let mix = AVMutableAudioMix(); mix.inputParameters = ambParams + [voParams] + extra

// ---- Picture: subtitles, fade to black, end card (Core Animation over the video) ----
let firstV = try await AVURLAsset(url: clipsDir.appendingPathComponent(clips[0] + ".mp4")).loadTracks(withMediaType: .video).first!
let size = try await firstV.load(.naturalSize)
let fps = try await firstV.load(.nominalFrameRate)
let vc = AVMutableVideoComposition()
// 60 fps from the 120 fps interpolated pictures (the clips themselves are 24 fps)
// fps=120 shows every interpolated picture (default 60).
vc.renderSize = size; vc.frameDuration = CMTime(value: 1, timescale: opts["interp"] == "off" ? CMTimeScale(fps.rounded()) : CMTimeScale(opts["fps"] ?? "60") ?? 60)
// One instruction per clip body, plus a crossfade instruction for each overlap.
var instrs: [AVMutableVideoCompositionInstruction] = []
func instruction(_ range: CMTimeRange, _ layers: [AVMutableVideoCompositionLayerInstruction]) {
    guard range.duration > .zero else { return }
    let x = AVMutableVideoCompositionInstruction()
    x.timeRange = range; x.backgroundColor = NSColor.black.cgColor; x.layerInstructions = layers
    instrs.append(x)
}
for (i, sp) in spans.enumerated() {
    let bodyStart = i == 0 ? CMTime.zero : spans[i - 1].end
    let bodyEnd = i + 1 < spans.count ? spans[i + 1].start : total
    instruction(CMTimeRange(start: bodyStart, end: bodyEnd), [AVMutableVideoCompositionLayerInstruction(assetTrack: vTracks[sp.track])])
    if i + 1 < spans.count {
        let nx = spans[i + 1], overlap = CMTimeRange(start: nx.start, end: sp.end)
        let from = AVMutableVideoCompositionLayerInstruction(assetTrack: vTracks[sp.track])
        from.setOpacityRamp(fromStartOpacity: 1, toEndOpacity: 0, timeRange: overlap)
        instruction(overlap, [from, AVMutableVideoCompositionLayerInstruction(assetTrack: vTracks[nx.track])])
    }
}
vc.instructions = instrs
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
    let pad: CGFloat = 20
    let b = str.boundingRect(with: CGSize(width: width, height: 2000), options: [.usesLineFragmentOrigin])
    let w = width + pad * 2, h = ceil(b.height) + pad * 2, scale: CGFloat = 2
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(w * scale), pixelsHigh: Int(h * scale),
                               bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                               colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    rep.size = NSSize(width: w, height: h)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let rect = NSRect(x: pad, y: pad, width: width, height: ceil(b.height))
    if shadow {
        // Readable over bright water and white flashes: a wide soft shadow, a tight dark shadow,
        // and a thin dark outline under the white letters.
        let outline = NSMutableAttributedString(attributedString: str)
        outline.addAttributes([.strokeColor: NSColor(white: 0, alpha: 0.85), .strokeWidth: 9.0,
                               .foregroundColor: NSColor(white: 0, alpha: 0.85)], range: NSRange(location: 0, length: str.length))
        for (blur, alpha) in [(14.0, 0.75), (4.0, 0.95)] as [(CGFloat, CGFloat)] {
            NSGraphicsContext.saveGraphicsState()
            let sh = NSShadow(); sh.shadowColor = NSColor(white: 0, alpha: alpha); sh.shadowBlurRadius = blur
            sh.shadowOffset = NSSize(width: 0, height: -1); sh.set()
            outline.draw(with: rect, options: [.usesLineFragmentOrigin])
            NSGraphicsContext.restoreGraphicsState()
        }
    }
    str.draw(with: rect, options: [.usesLineFragmentOrigin])
    NSGraphicsContext.restoreGraphicsState()
    let l = CALayer(); l.contents = rep.cgImage; l.frame = CGRect(x: 0, y: 0, width: w, height: h)
    return l
}

// The flash: up to full white as it blooms, then straight into the next clip (which starts white) at its brightest.
let white = CALayer(); white.frame = parent.frame; white.backgroundColor = NSColor.white.cgColor
let nextAfterFlash = clips[clips.firstIndex(of: flashClip)! + 1]
fade(white, from: outTime(flashClip, flashAt), to: clipStart[nextAfterFlash]!.seconds + 0.8, inDur: 0.6, outDur: 0.8)
parent.addSublayer(white)

struct Sub: Decodable { let line: String; let text: String; let start: Double; let end: Double }
var srt = ""
if subsPath != "none" {
    let subs = try JSONDecoder().decode([Sub].self, from: Data(contentsOf: URL(fileURLWithPath: subsPath)))
    let timed = subs.map { s in (s, voStart[s.line]! + s.start - 0.1, voStart[s.line]! + s.end + 0.5) }
    // Subtitles in the logo's tagline face (Cormorant Garamond Italic SemiBold, steam/logo/fonts/, SIL OFL).
    // Its small x-height needs a larger size than the wordmark's Cinzel did (0.027 of the height).
    let subSize = size.height * 0.0334
    let fontURL = scriptDir.deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("steam/logo/fonts/CormorantGaramond-Italic.ttf")
    var font = NSFont.systemFont(ofSize: subSize, weight: .semibold)
    if let descs = CTFontManagerCreateFontDescriptorsFromURL(fontURL as CFURL) as? [CTFontDescriptor], let d = descs.first {
        let wght = 0x77676874   // 'wght': the font is variable; 600 = SemiBold
        let dv = CTFontDescriptorCreateCopyWithAttributes(d, [kCTFontVariationAttribute: [wght: 600]] as CFDictionary)
        font = CTFontCreateWithFontDescriptor(dv, subSize, nil) as NSFont
    } else { print("subtitle font not found, using the system font:", fontURL.path) }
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
    let w = size.width * 0.85, h = w * CGFloat(cg.height) / CGFloat(cg.width)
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
fade(logoLayer, from: videoEnd.seconds - logoIn, to: total.seconds, inDur: logoFadeIn, outDur: logoFadeOut)
parent.addSublayer(logoLayer)
vc.animationTool = AVVideoCompositionCoreAnimationTool(postProcessingAsVideoLayer: videoLayer, in: parent)

try? FileManager.default.removeItem(at: outURL)
let export = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetHighestQuality)!
export.outputURL = outURL; export.outputFileType = .mp4; export.audioMix = mix; export.videoComposition = vc
export.audioTimePitchAlgorithm = .spectral   // sped-up stretches keep their pitch
await export.export()
if export.status == .completed {
    if !srt.isEmpty {
        let srtURL = outURL.deletingPathExtension().appendingPathExtension("en.srt")
        try srt.write(to: srtURL, atomically: true, encoding: .utf8); print("srt:", srtURL.path)
    }
    if voiceInGame {
        let cuesURL = outURL.deletingPathExtension().appendingPathExtension("cues.json")
        // "cues": the English times (and the fallback); "languages": each language's own
        func list(_ starts: [String: Double], _ indent: String) -> String {
            voCues.compactMap { c in starts[c.line].map { String(format: "%@{\"line\": \"%@\", \"at\": %.2f}", indent, c.line, $0) } }.joined(separator: ",\n")
        }
        let perLang = gameLangs.map { "  {\"lang\": \"\($0)\", \"cues\": [\n\(list(langStart[$0] ?? [:], "    "))\n  ]}" }.joined(separator: ",\n")
        try "{\"cues\": [\n\(list(voStart, "  "))\n],\n\"languages\": [\n\(perLang)\n]}\n".write(to: cuesURL, atomically: true, encoding: .utf8)
        print("cues:", cuesURL.path)
    }
    print(String(format: "OK %@  (%.1f s)", outURL.path, total.seconds))
} else {
    print("FAILED", export.status.rawValue, export.error?.localizedDescription ?? ""); exit(1)
}
