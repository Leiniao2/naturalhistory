#!/usr/bin/env python3
"""Placeholder ground decals for the habitat camps (HabitatCamp / HabitatGrove.DecalFor).

    python3 tools/camps/make_decals.py [key ...]

Writes Assets/Resources/Camps/Decals/<key>.png (512 px, top-down, no alpha: the shader fades the
edge). They are drawn with plain noise, pebbles, twigs and leaves so the camps work without any
painted art; paint better ones with Google Flow (decal_prompts.json) and save them over these
under the same names. Keys: see KEYS (the ground a camp stands on, by period and place).
"""
import json, math, os, random, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "Assets", "Resources", "Camps", "Decals")
N = 512

# key: (base colour, variation, [(item, count, colour, (min, max) size px)])
KEYS = {
    "rock":      ((118, 112, 104), 0.28, [("pebble", 70, (92, 88, 84), (6, 22)), ("crack", 14, (50, 46, 42), (30, 90)), ("lichen", 12, (120, 140, 80), (10, 26))]),
    "mat":       ((92, 104, 72),  0.22, [("blob", 40, (120, 112, 80), (14, 40)), ("blob", 30, (70, 92, 70), (10, 30)), ("pebble", 20, (110, 100, 90), (5, 12))]),
    "moss":      ((70, 100, 48),  0.30, [("blob", 60, (88, 124, 56), (10, 34)), ("blob", 30, (52, 82, 44), (8, 24)), ("pebble", 22, (116, 110, 100), (5, 14)), ("twig", 8, (96, 74, 48), (20, 50))]),
    "fern":      ((78, 84, 46),   0.26, [("leaf", 120, (106, 112, 54), (12, 28)), ("leaf", 70, (74, 96, 46), (10, 24)), ("twig", 22, (92, 68, 42), (30, 70)), ("pebble", 18, (116, 108, 96), (5, 12))]),
    "litter":    ((86, 66, 42),   0.28, [("leaf", 160, (132, 92, 40), (10, 26)), ("leaf", 100, (96, 64, 34), (10, 24)), ("leaf", 40, (70, 90, 40), (10, 22)), ("twig", 34, (86, 60, 38), (30, 80)), ("pebble", 22, (112, 106, 98), (5, 13))]),
    "grass":     ((122, 126, 62), 0.22, [("blade", 420, (150, 150, 74), (14, 34)), ("blade", 240, (96, 112, 52), (12, 28)), ("pebble", 22, (122, 114, 100), (5, 14)), ("twig", 10, (110, 84, 52), (24, 56))]),
    "dryearth":  ((150, 118, 76), 0.22, [("blade", 200, (178, 150, 92), (12, 30)), ("pebble", 50, (136, 118, 96), (5, 16)), ("twig", 20, (112, 82, 52), (24, 64)), ("crack", 10, (96, 74, 48), (30, 80))]),
    "sand":      ((206, 184, 132), 0.12, [("ripple", 26, (186, 162, 112), (120, 300)), ("pebble", 36, (150, 130, 104), (4, 12)), ("twig", 8, (124, 96, 62), (20, 50)), ("speck", 260, (230, 214, 168), (1, 3))]),
    "mud":       ((74, 60, 42),   0.24, [("puddle", 10, (58, 78, 82), (20, 60)), ("pebble", 34, (104, 96, 84), (5, 14)), ("twig", 28, (66, 48, 30), (26, 70)), ("blade", 90, (82, 100, 54), (12, 26))]),
    "snow":      ((232, 238, 244), 0.06, [("drift", 16, (206, 218, 232), (60, 150)), ("pebble", 22, (128, 124, 120), (4, 12)), ("twig", 10, (96, 76, 56), (22, 56)), ("speck", 320, (255, 255, 255), (1, 3))]),
    "gravel":    ((130, 122, 110), 0.26, [("pebble", 190, (112, 104, 96), (5, 16)), ("pebble", 110, (156, 146, 130), (4, 12)), ("pebble", 28, (90, 86, 82), (14, 30)), ("blade", 40, (110, 122, 70), (10, 22))]),
    "seasand":   ((196, 178, 134), 0.12, [("ripple", 30, (172, 154, 112), (120, 300)), ("shell", 26, (236, 220, 200), (8, 20)), ("pebble", 34, (140, 126, 106), (4, 12)), ("speck", 240, (226, 212, 170), (1, 3))]),
    "seamud":    ((92, 94, 84),   0.18, [("blob", 40, (78, 80, 72), (20, 60)), ("pebble", 18, (120, 116, 104), (4, 10)), ("shell", 8, (200, 190, 170), (6, 14)), ("speck", 160, (112, 112, 100), (1, 3))]),
    "rubble":    ((176, 160, 134), 0.24, [("shell", 70, (236, 214, 190), (8, 24)), ("pebble", 90, (156, 142, 122), (5, 18)), ("branch", 14, (226, 190, 170), (24, 60)), ("pebble", 20, (110, 104, 98), (12, 26))]),
    "seamat":    ((100, 108, 78), 0.20, [("blob", 50, (128, 120, 84), (14, 44)), ("blob", 40, (78, 96, 72), (10, 30)), ("pebble", 26, (118, 108, 96), (5, 14))]),
}


def clamp(c): return tuple(max(0, min(255, int(v))) for v in c)
def jit(c, rng, a=0.12):
    k = 1 + rng.uniform(-a, a); return clamp([v * k for v in c])


def base(rgb, var, rng):
    lo = Image.effect_noise((64, 64), 60).resize((N, N), Image.BICUBIC)
    mid = Image.effect_noise((160, 160), 50).resize((N, N), Image.BICUBIC)
    hi = Image.effect_noise((N, N), 30)
    n = ImageChops.add(ImageChops.add(lo, mid, 2, -128), hi, 3, -64 if False else 0)
    n = Image.blend(Image.blend(lo, mid, 0.5), hi, 0.25).filter(ImageFilter.GaussianBlur(0.6))
    out = Image.new("RGB", (N, N), tuple(rgb))
    shade = n.point(lambda v: int(255 * (1 - var + 2 * var * v / 255)))
    return ImageChops.multiply(out, Image.merge("RGB", (shade, shade, shade)))


def wrap(draw_fn, x, y, r):
    """Draw at (x, y) and again across the edges it crosses, so the texture tiles."""
    for dx in (-N, 0, N):
        for dy in (-N, 0, N):
            if -r <= x + dx < N + r and -r <= y + dy < N + r: draw_fn(x + dx, y + dy)


def item(d, kind, col, size, rng):
    x, y = rng.uniform(0, N), rng.uniform(0, N)
    s = rng.uniform(*size)
    c = jit(col, rng)
    if kind == "pebble":
        e = rng.uniform(0.65, 1.0); a = rng.uniform(0, math.pi)
        def f(px, py):
            d.ellipse((px - s / 2 + s * 0.08, py - s * e / 2 + s * 0.12, px + s / 2 + s * 0.08, py + s * e / 2 + s * 0.12), fill=clamp([v * 0.45 for v in c]))   # shadow
            d.ellipse((px - s / 2, py - s * e / 2, px + s / 2, py + s * e / 2), fill=c)
            d.ellipse((px - s * 0.3, py - s * e * 0.34, px + s * 0.08, py - s * e * 0.05), fill=clamp([v * 1.22 for v in c]))                            # highlight
        wrap(f, x, y, s)
    elif kind in ("twig", "branch"):
        a = rng.uniform(0, math.pi); w = max(2, s / 14)
        def f(px, py):
            ex, ey = px + math.cos(a) * s, py + math.sin(a) * s
            d.line((px + 2, py + 3, ex + 2, ey + 3), fill=clamp([v * 0.4 for v in c]), width=int(w + 1))
            d.line((px, py, ex, ey), fill=c, width=int(w))
            mx, my = px + (ex - px) * 0.55, py + (ey - py) * 0.55; b = a + rng.choice((-0.7, 0.7))
            d.line((mx, my, mx + math.cos(b) * s * 0.35, my + math.sin(b) * s * 0.35), fill=c, width=max(1, int(w * 0.6)))
        wrap(f, x, y, s)
    elif kind == "leaf":
        a = rng.uniform(0, math.pi); w = s * rng.uniform(0.35, 0.55)
        def f(px, py):
            ux, uy = math.cos(a), math.sin(a)
            pts = [(px - ux * s / 2, py - uy * s / 2), (px - uy * w / 2, py + ux * w / 2), (px + ux * s / 2, py + uy * s / 2), (px + uy * w / 2, py - ux * w / 2)]
            d.polygon(pts, fill=c)
            d.line((px - ux * s / 2, py - uy * s / 2, px + ux * s / 2, py + uy * s / 2), fill=clamp([v * 0.7 for v in c]), width=1)
        wrap(f, x, y, s)
    elif kind == "blade":
        a = rng.uniform(-0.9, 0.9) - math.pi / 2
        def f(px, py): d.line((px, py, px + math.cos(a) * s, py + math.sin(a) * s), fill=c, width=2)
        wrap(f, x, y, s)
    elif kind in ("blob", "drift", "puddle"):
        def f(px, py):
            d.ellipse((px - s, py - s * 0.7, px + s, py + s * 0.7), fill=c)
            if kind == "puddle": d.ellipse((px - s * 0.6, py - s * 0.4, px + s * 0.4, py + s * 0.1), fill=clamp([v * 1.25 for v in c]))
        wrap(f, x, y, s * 2)
    elif kind == "ripple":
        def f(px, py): d.arc((px - s, py - s * 0.12, px + s, py + s * 0.12), 190, 350, fill=c, width=3)
        wrap(f, x, y, s)
    elif kind == "shell":
        def f(px, py):
            d.pieslice((px - s / 2, py - s / 2, px + s / 2, py + s / 2), 200, 340, fill=c)
            for k in range(5):
                a = math.radians(210 + 30 * k)
                d.line((px, py, px + math.cos(a) * s / 2, py + math.sin(a) * s / 2), fill=clamp([v * 0.78 for v in c]), width=1)
        wrap(f, x, y, s)
    elif kind == "crack":
        def f(px, py):
            a = rng.uniform(0, math.pi * 2); pts = [(px, py)]
            for _ in range(5): a += rng.uniform(-0.8, 0.8); px += math.cos(a) * s / 5; py += math.sin(a) * s / 5; pts.append((px, py))
            d.line(pts, fill=c, width=2)
        wrap(f, x, y, s)
    elif kind == "lichen":
        def f(px, py): d.ellipse((px - s / 2, py - s / 2, px + s / 2, py + s / 2), fill=c)
        wrap(f, x, y, s)
    else:  # speck
        def f(px, py): d.ellipse((px, py, px + s, py + s), fill=c)
        wrap(f, x, y, s)


def make(key):
    rgb, var, items = KEYS[key]
    rng = random.Random(sum(map(ord, key)) * 7919)
    img = base(rgb, var, rng)
    d = ImageDraw.Draw(img)
    for kind, count, col, size in items:
        for _ in range(count): item(d, kind, col, size, rng)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, key + ".png"), optimize=True)


if __name__ == "__main__":
    for k in (sys.argv[1:] or KEYS): make(k); print(k)
