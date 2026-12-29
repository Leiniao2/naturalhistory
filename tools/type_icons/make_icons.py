#!/usr/bin/env python3
"""Icons of the attack and defense types (Assets/Resources/Data/damage_types.json, World/DamageTypes).

Each is a badge in the type's colour with a glyph: a round badge for an attack type, a shield for a
defense type. Drawn at 4x and scaled down for smooth edges. Writes Assets/Resources/UI/Types/<id>.png
(and a .meta next to a new one, so Unity imports it as an uncompressed UI texture).

Usage: python3 tools/type_icons/make_icons.py [--sheet out.png]
"""
import json
import math
import os
import sys
import uuid

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "Assets", "Resources", "Data", "damage_types.json")
OUT = os.path.join(ROOT, "Assets", "Resources", "UI", "Types")
SIZE, K = 128, 4
N = SIZE * K


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def light(c):
    r, g, b = c
    return 0.299 * r + 0.587 * g + 0.114 * b > 165


class Pen:
    """Draws in a unit square (0..1, y down) mapped onto the badge's inner area."""

    def __init__(self, d, box, ink):
        self.d, self.ink = d, ink
        self.x0, self.y0, self.s = box

    def p(self, x, y):
        return (self.x0 + x * self.s, self.y0 + y * self.s)

    def w(self, v):
        return max(1, int(v * self.s))

    def poly(self, pts, fill=None):
        self.d.polygon([self.p(x, y) for x, y in pts], fill=fill or self.ink)

    def line(self, pts, width, fill=None):
        self.d.line([self.p(x, y) for x, y in pts], fill=fill or self.ink, width=self.w(width), joint="curve")
        r = self.w(width) / 2
        for x, y in (pts[0], pts[-1]):
            cx, cy = self.p(x, y)
            self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill or self.ink)

    def circle(self, x, y, r, fill=None, outline=None, width=0.0):
        cx, cy = self.p(x, y)
        R = r * self.s
        self.d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=fill, outline=outline, width=self.w(width) if width else 0)

    def arc(self, x, y, r, a0, a1, width, fill=None):
        cx, cy = self.p(x, y)
        R = r * self.s
        self.d.arc([cx - R, cy - R, cx + R, cy + R], a0, a1, fill=fill or self.ink, width=self.w(width))


def drop(cx, cy, r, tip):
    """A droplet: round bottom at (cx, cy) radius r, point at height tip above."""
    pts = []
    for i in range(0, 361, 10):
        a = math.radians(i)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    top = [(cx - r * 0.95, cy - r * 0.3), (cx, cy - tip), (cx + r * 0.95, cy - r * 0.3)]
    return pts, top


def curve(f, n=40):
    return [f(i / n) for i in range(n + 1)]


# ---------- glyphs (unit square) ----------

def g_light(p, bg):
    p.circle(0.5, 0.5, 0.17, fill=p.ink)
    for i in range(8):
        a = math.radians(i * 45)
        p.line([(0.5 + 0.26 * math.cos(a), 0.5 + 0.26 * math.sin(a)), (0.5 + 0.40 * math.cos(a), 0.5 + 0.40 * math.sin(a))], 0.07)


def g_acid(p, bg):
    pts, top = drop(0.44, 0.60, 0.22, 0.48)
    p.poly(pts); p.poly(top)
    p.circle(0.74, 0.34, 0.07, fill=p.ink)
    p.circle(0.80, 0.56, 0.045, fill=p.ink)
    p.circle(0.38, 0.62, 0.06, fill=bg)


def g_electric(p, bg):
    p.poly([(0.58, 0.08), (0.24, 0.55), (0.47, 0.55), (0.38, 0.92), (0.76, 0.42), (0.53, 0.42), (0.66, 0.08)])


def g_sound(p, bg):
    p.poly([(0.14, 0.40), (0.28, 0.40), (0.44, 0.24), (0.44, 0.76), (0.28, 0.60), (0.14, 0.60)])
    for r in (0.16, 0.28, 0.40):
        p.arc(0.44, 0.5, r, -50, 50, 0.065)


def g_water(p, bg):
    for y in (0.32, 0.52, 0.72):
        p.line(curve(lambda t, y=y: (0.12 + 0.76 * t, y + 0.07 * math.sin(t * math.pi * 3))), 0.075)


def g_shear(p, bg):
    for k in (-1, 0, 1):  # three claw slashes
        x = 0.5 + k * 0.2
        p.poly([(x + 0.10, 0.12), (x + 0.04, 0.16), (x - 0.12, 0.86), (x - 0.06, 0.84)])


def g_strike(p, bg):
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5 - 90)
        r = 0.42 if i % 2 == 0 else 0.2
        pts.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
    p.poly(pts)
    p.circle(0.5, 0.5, 0.09, fill=bg)


def g_pierce(p, bg):
    p.line([(0.20, 0.80), (0.62, 0.38)], 0.08)
    p.poly([(0.86, 0.14), (0.52, 0.30), (0.70, 0.48)])
    p.poly([(0.16, 0.72), (0.28, 0.84), (0.22, 0.90), (0.10, 0.78)])


def g_entangle(p, bg):
    pts = curve(lambda t: (0.5 + (0.04 + 0.36 * t) * math.cos(t * 5.5 * math.pi), 0.5 + (0.04 + 0.36 * t) * math.sin(t * 5.5 * math.pi)), 120)
    p.line(pts, 0.065)


def g_poison(p, bg):
    for x in (0.36, 0.64):  # two fangs and a drop
        p.poly([(x - 0.11, 0.14), (x + 0.11, 0.14), (x, 0.56)])
    pts, top = drop(0.5, 0.78, 0.1, 0.22)
    p.poly(pts); p.poly(top)


def g_heat(p, bg):
    pts = [(0.5, 0.08), (0.66, 0.30), (0.62, 0.18), (0.80, 0.46), (0.80, 0.68), (0.70, 0.84), (0.5, 0.92),
           (0.30, 0.84), (0.20, 0.68), (0.22, 0.48), (0.32, 0.30), (0.36, 0.46), (0.42, 0.26)]
    p.poly(pts)
    p.poly([(0.5, 0.50), (0.60, 0.66), (0.58, 0.80), (0.5, 0.86), (0.42, 0.80), (0.40, 0.66)], fill=bg)


def g_mind(p, bg):
    pts = curve(lambda t: (0.10 + 0.8 * t, 0.5 - 0.26 * math.sin(t * math.pi)), 30) + \
          curve(lambda t: (0.90 - 0.8 * t, 0.5 + 0.26 * math.sin(t * math.pi)), 30)
    p.poly(pts)
    p.circle(0.5, 0.5, 0.15, fill=bg)
    p.circle(0.5, 0.5, 0.075, fill=p.ink)


def g_swarm(p, bg):
    for x, y, r in ((0.30, 0.34, 0.11), (0.62, 0.28, 0.09), (0.70, 0.58, 0.12), (0.38, 0.66, 0.10), (0.50, 0.47, 0.07), (0.20, 0.52, 0.06), (0.82, 0.40, 0.05)):
        p.circle(x, y, r, fill=p.ink)


def g_smoke(p, bg):
    for x, y, r in ((0.32, 0.58, 0.17), (0.52, 0.44, 0.21), (0.70, 0.60, 0.16), (0.50, 0.66, 0.16)):
        p.circle(x, y, r, fill=p.ink)
    p.circle(0.40, 0.48, 0.05, fill=bg)


def g_spines(p, bg):
    p.poly(curve(lambda t: (0.14 + 0.72 * t, 0.80 - 0.32 * math.sin(t * math.pi)), 30) + [(0.86, 0.84), (0.14, 0.84)])
    for i in range(7):
        a = math.radians(200 + i * 23.3)
        x, y = 0.5 + 0.34 * math.cos(a), 0.80 + 0.32 * math.sin(a) * 1.0
        p.poly([(x - 0.045 * math.sin(a), y + 0.045 * math.cos(a)), (x + 0.045 * math.sin(a), y - 0.045 * math.cos(a)),
                (0.5 + 0.62 * math.cos(a), 0.80 + 0.66 * math.sin(a))])


def g_hair(p, bg):
    for x in (0.22, 0.40, 0.58, 0.76):
        p.line(curve(lambda t, x=x: (x + 0.07 * math.sin(t * math.pi * 2.2), 0.14 + 0.72 * t)), 0.07)


def g_chitin(p, bg):
    p.circle(0.5, 0.52, 0.36, fill=p.ink)
    p.line([(0.5, 0.18), (0.5, 0.88)], 0.05, fill=bg)
    for y in (0.40, 0.60):
        p.arc(0.5, y - 0.18, 0.40, 55, 125, 0.04, fill=bg)
    p.circle(0.5, 0.15, 0.10, fill=p.ink)


def g_calcium(p, bg):
    pts = curve(lambda t: (0.5 + 0.38 * math.exp(-2.1 * t) * math.cos(t * 4.6 * math.pi), 0.52 + 0.38 * math.exp(-2.1 * t) * math.sin(t * 4.6 * math.pi)), 150)
    p.circle(0.5, 0.52, 0.40, fill=p.ink)
    p.line(pts, 0.05, fill=bg)


def g_keratin(p, bg):
    # overlapping scales: each row drawn over the one below it, its rounded edge outlined
    for row, y in reversed(list(enumerate((0.24, 0.40, 0.56, 0.72)))):
        for i in range(3 if row % 2 == 0 else 4):
            x = 0.27 + i * 0.23 - (0.115 if row % 2 else 0)
            box = [*p.p(x - 0.13, y - 0.13), *p.p(x + 0.13, y + 0.13)]
            p.d.ellipse(box, fill=p.ink)
            p.d.arc(box, 10, 170, fill=bg, width=p.w(0.03))


def g_toxic(p, bg):
    p.circle(0.5, 0.42, 0.28, fill=p.ink)
    p.poly([(0.34, 0.60), (0.66, 0.60), (0.62, 0.80), (0.38, 0.80)])
    p.circle(0.40, 0.42, 0.075, fill=bg)
    p.circle(0.60, 0.42, 0.075, fill=bg)
    for x in (0.45, 0.55):
        p.line([(x, 0.68), (x, 0.80)], 0.03, fill=bg)


def g_silica(p, bg):
    p.poly([(0.5, 0.08), (0.80, 0.30), (0.80, 0.70), (0.5, 0.92), (0.20, 0.70), (0.20, 0.30)])
    p.line([(0.5, 0.08), (0.5, 0.92)], 0.03, fill=bg)
    p.line([(0.20, 0.30), (0.5, 0.48), (0.80, 0.30)], 0.03, fill=bg)


def g_numb(p, bg):
    for x, y, s in ((0.30, 0.62, 0.26), (0.56, 0.38, 0.20), (0.74, 0.20, 0.14)):
        p.line([(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x - s / 2, y + s / 2), (x + s / 2, y + s / 2)], 0.06)


def g_sonar(p, bg):
    p.circle(0.22, 0.5, 0.08, fill=p.ink)
    for r in (0.18, 0.32, 0.46):
        p.arc(0.22, 0.5, r, -40, 40, 0.06)
    p.arc(0.95, 0.5, 0.30, 140, 220, 0.04)


def g_electrosense(p, bg):
    for i in range(5):
        a = math.radians(200 + i * 35)
        p.circle(0.5 + 0.34 * math.cos(a), 0.62 + 0.34 * math.sin(a), 0.055, fill=p.ink)
    p.poly([(0.56, 0.36), (0.40, 0.64), (0.52, 0.64), (0.46, 0.90), (0.64, 0.58), (0.52, 0.58), (0.60, 0.36)])


def g_blubber(p, bg):
    for y in (0.28, 0.50, 0.72):
        x0, x1, h = 0.14, 0.86, 0.085
        p.d.rounded_rectangle([*p.p(x0, y - h), *p.p(x1, y + h)], radius=h * p.s, fill=p.ink)


GLYPHS = {k[2:]: v for k, v in globals().items() if k.startswith("g_")}


def badge(t, defense):
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = rgb(t["color"])
    edge = shade(c, 0.55)
    m = N * 0.04
    if defense:
        shield = [(0.5, 0.04), (0.92, 0.17), (0.88, 0.58), (0.72, 0.82), (0.5, 0.96), (0.28, 0.82), (0.12, 0.58), (0.08, 0.17)]
        outer = [(x * N, y * N) for x, y in shield]
        d.polygon(outer, fill=edge)
        inner = [(0.5 + (x - 0.5) * 0.86, 0.5 + (y - 0.5) * 0.86) for x, y in shield]
        d.polygon([(x * N, y * N) for x, y in inner], fill=c)
        box = (N * 0.24, N * 0.20, N * 0.52)
    else:
        d.ellipse([m, m, N - m, N - m], fill=edge)
        w = N * 0.05
        d.ellipse([m + w, m + w, N - m - w, N - m - w], fill=c)
        box = (N * 0.22, N * 0.22, N * 0.56)
    ink = (40, 34, 30, 255) if light(c) else (255, 255, 255, 255)
    GLYPHS[t["id"]](Pen(d, box, ink), c + (255,))
    return img.resize((SIZE, SIZE), Image.LANCZOS)


# the import settings of the other UI icons (Resources/UI/Icons), with a guid of its own
META_TEMPLATE = os.path.join(ROOT, "Assets", "Resources", "UI", "Icons", "evolve.png.meta")


def meta():
    import re
    return re.sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, open(META_TEMPLATE).read(), count=1, flags=re.M)


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(OUT + ".meta"):
        open(OUT + ".meta", "w").write(f"fileFormatVersion: 2\nguid: {uuid.uuid4().hex}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n")
    icons = []
    for defense, key in ((False, "attacks"), (True, "defenses")):
        for t in data[key]:
            img = badge(t, defense)
            path = os.path.join(OUT, t["id"] + ".png")
            img.save(path)
            if not os.path.exists(path + ".meta"):
                open(path + ".meta", "w").write(meta())
            icons.append((t, img))
    if "--sheet" in sys.argv:  # a contact sheet to look at them
        cols = 7
        sheet = Image.new("RGBA", (cols * 150, ((len(icons) + cols - 1) // cols) * 170), (60, 56, 52, 255))
        d = ImageDraw.Draw(sheet)
        for i, (t, img) in enumerate(icons):
            x, y = (i % cols) * 150 + 11, (i // cols) * 170 + 6
            sheet.alpha_composite(img, (x, y))
            d.text((x, y + 132), t["id"], fill=(230, 230, 230, 255))
        sheet.save(sys.argv[sys.argv.index("--sheet") + 1])
    print(len(icons), "icons ->", OUT)


if __name__ == "__main__":
    main()
