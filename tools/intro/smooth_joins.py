#!/usr/bin/env python3
"""Smooth the joins of the assembled intro: at each straight cut between clips (exact-frame joins that
still differ a little in detail, since every clip was upscaled on its own), the 5 frames around the cut
are replaced by RIFE in-betweens of the frames 3 before and 3 after it, so the change spreads over
~0.1 s instead of popping. Joins blended by make_intro.swift (its longDissolve) are left alone.

Usage: tools/intro/smooth_joins.py <make_intro log> <intro.mp4> <out.mp4> [skip=clip,...] [only=clip,...]
The log is make_intro.swift's output; its "<clip>  <dur> s  at  <start>" lines give the joins.
Needs ffmpeg and rife-ncnn-vulkan (RIFE env var: its folder, as for interpolate.sh).
"""
import os, re, subprocess, sys, tempfile

log, src, out = sys.argv[1:4]
skip = set()
only, spans = set(), {}
for a in sys.argv[4:]:
    if a.startswith("skip="): skip |= set(filter(None, a[5:].split(",")))
    if a.startswith("only="): only |= set(filter(None, a[5:].split(",")))
    if a.startswith("span="):                # span=clip:N — morph N frames either side (default 3)
        for x in a[5:].split(","):
            c, n = x.rsplit(":", 1); spans[c] = int(n)
rife = os.environ.get("RIFE", os.path.expanduser("~/tools/rife-ncnn-vulkan-20221029-macos"))

def probe(key):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", f"stream={key}",
                           "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
num, den = map(int, probe("r_frame_rate").split("/"))
fps = num / den

starts = []
for line in open(log):
    if "→" in line: continue                 # voiceover lines ("V1  11.6 s  at  0.20 → 11.80")
    m = re.match(r"^(\S+)\s+[\d.]+ s\s+at\s+([\d.]+)", line)
    if m: starts.append((m.group(1), float(m.group(2))))
joins = [(name, t) for i, (name, t) in enumerate(starts) if i > 0 and name not in skip and (not only or name in only)]
print(f"{len(joins)} joins at {fps:g} fps")

work = tempfile.mkdtemp(prefix="nh_joins_")
inputs, filters, last = ["-i", src], [], "[0:v]"
for j, (name, t) in enumerate(joins):
    k = round(t * fps)                       # first frame of the next clip
    h = spans.get(name, 3)                   # morph from frame k-h to k+h
    d = os.path.join(work, f"j{j}"); os.makedirs(d)
    a, b = os.path.join(d, "a.png"), os.path.join(d, "b.png")
    for path, n in ((a, k - h), (b, k + h)):
        subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"select=eq(n\\,{n})", "-frames:v", "1", "-y", path], check=True)
    for i in range(1, 2 * h):                # replaces frames k-h+1 … k+h-1
        subprocess.run([os.path.join(rife, "rife-ncnn-vulkan"), "-0", a, "-1", b, "-o", os.path.join(d, f"m{i}.png"),
                        "-m", os.path.join(rife, "rife-v4.6"), "-s", f"{i / (2 * h):.4f}"], check=True, capture_output=True)
    inputs += ["-framerate", f"{num}/{den}", "-i", os.path.join(d, "m%d.png")]
    start = (k - h + 1) / fps
    filters.append(f"[{j + 1}:v]setpts=PTS+{start:.6f}/TB[p{j}]")
    filters.append(f"{last}[p{j}]overlay=eof_action=pass:enable='between(n,{k - h + 1},{k + h - 1})'[v{j}]")
    last = f"[v{j}]"
    print(f"  {name:36s} at {t:7.2f} s  (frames {k - h + 1}–{k + h - 1})")

cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(filters), "-map", last, "-map", "0:a?",
       "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", out]
subprocess.run(cmd, check=True)
print("OK", out)
