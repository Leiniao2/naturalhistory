#!/usr/bin/env python3
"""Icons of the abilities without an attack or defense type (UI/TypeChips, World/Abilities).

A typed ability shows its type's badge (make_icons.py: round for an attack, a shield for a
defense). The others get a badge by what they are about, its outline telling the kind:
  default       a rounded square (ambush, regeneration, herding, dormancy...)
  move          a pennant pointing ahead (sprint, flagellum)
  sense         an eye (keen eyes, vigilance, camouflage)
  breed         an egg (prolific)
and its colour and glyph whether it is active (an action of its own, amber, with a chevron or a
burst) or passive (always on, slate, with a ring or a still mark). Same drawing as make_icons.py.
Writes Assets/Resources/UI/Types/ability_<kind>_<active|passive>.png (and a .meta for a new one).

Usage: python3 tools/type_icons/make_ability_icons.py [--sheet out.png]
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_icons import Pen, OUT, SIZE, N, shade, rgb, meta  # noqa: E402

COLORS = {"active": rgb("#D9A030"), "passive": rgb("#5E8C8A")}
INK = (255, 255, 255, 255)


def outline(kind):
    """The badge's outline in the unit square, and the inner box the glyph is drawn in."""
    if kind == "move":
        return [(0.06, 0.18), (0.66, 0.18), (0.96, 0.5), (0.66, 0.82), (0.06, 0.82)], (0.16, 0.22, 0.56)
    if kind == "sense":
        pts = [(0.03 + 0.94 * t / 40, 0.5 - 0.40 * math.sin(math.pi * t / 40)) for t in range(41)]  # an almond, pointed at the corners
        pts += [(0.97 - 0.94 * t / 40, 0.5 + 0.40 * math.sin(math.pi * t / 40)) for t in range(41)]
        return pts, (0.25, 0.25, 0.50)
    if kind == "breed":
        pts = []
        for i in range(72):
            a = math.radians(i * 5)
            y = math.sin(a)
            r = 0.36 * (1.0 - 0.16 * -y)  # narrower at the top
            pts.append((0.5 + r * math.cos(a), 0.56 + 0.42 * y))
        return pts, (0.24, 0.26, 0.52)
    r, k = 0.44, 0.16  # a rounded square
    pts = []
    for cx, cy, a0 in ((0.5 + r - k, 0.5 + r - k, 0), (0.5 - r + k, 0.5 + r - k, 90), (0.5 - r + k, 0.5 - r + k, 180), (0.5 + r - k, 0.5 - r + k, 270)):
        pts += [(cx + k * math.cos(math.radians(a0 + j * 10)), cy + k * math.sin(math.radians(a0 + j * 10))) for j in range(10)]
    return pts, (0.22, 0.22, 0.56)


def glyph(p, kind, active, bg):
    if kind == "move":
        if active:  # a dash: two chevrons
            for x in (0.22, 0.52):
                p.line([(x, 0.22), (x + 0.24, 0.5), (x, 0.78)], 0.1)
        else:  # paw prints walking on
            for x, y in ((0.28, 0.64), (0.64, 0.38)):
                p.circle(x, y, 0.13, fill=p.ink)
                for dx in (-0.12, 0.0, 0.12):
                    p.circle(x + dx, y - 0.19, 0.05, fill=p.ink)
        return
    if kind == "sense":
        p.circle(0.5, 0.5, 0.30, fill=p.ink)
        p.circle(0.5, 0.5, 0.14, fill=bg)
        if active:  # watching out: a glint
            p.circle(0.58, 0.42, 0.05, fill=p.ink)
        return
    if kind == "breed":
        if active:
            p.circle(0.34, 0.5, 0.17, fill=p.ink)
            p.circle(0.66, 0.5, 0.17, fill=p.ink)
            p.line([(0.5, 0.14), (0.5, 0.30)], 0.07)
            p.line([(0.42, 0.22), (0.58, 0.22)], 0.07)
        else:  # a cell dividing
            p.circle(0.36, 0.52, 0.2, fill=p.ink)
            p.circle(0.64, 0.52, 0.2, fill=p.ink)
            p.line([(0.5, 0.30), (0.5, 0.74)], 0.05, fill=bg)
        return
    if active:  # an action: a burst
        pts = []
        for i in range(12):
            a = math.radians(i * 30 - 90)
            r = 0.44 if i % 2 == 0 else 0.2
            pts.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
        p.poly(pts)
    else:  # always on: a ring round a dot
        p.circle(0.5, 0.5, 0.36, outline=p.ink, width=0.1)
        p.circle(0.5, 0.5, 0.12, fill=p.ink)


def badge(kind, active):
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = COLORS["active" if active else "passive"]
    pts, box = outline(kind)
    d.polygon([(x * N, y * N) for x, y in pts], fill=shade(c, 0.55))
    inner = [(0.5 + (x - 0.5) * 0.88, 0.5 + (y - 0.5) * 0.88) for x, y in pts]
    d.polygon([(x * N, y * N) for x, y in inner], fill=c)
    glyph(Pen(d, (box[0] * N, box[1] * N, box[2] * N), INK), kind, active, c + (255,))
    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    icons = []
    for kind in ("default", "move", "sense", "breed"):
        for active in (True, False):
            name = f"ability_{kind}_{'active' if active else 'passive'}"
            img = badge(kind, active)
            path = os.path.join(OUT, name + ".png")
            img.save(path)
            if not os.path.exists(path + ".meta"):
                open(path + ".meta", "w").write(meta())
            icons.append((name, img))
    if "--sheet" in sys.argv:
        sheet = Image.new("RGBA", (4 * 150, 2 * 170), (60, 56, 52, 255))
        dr = ImageDraw.Draw(sheet)
        for i, (name, img) in enumerate(icons):
            x, y = (i // 2) * 150 + 11, (i % 2) * 170 + 6
            sheet.alpha_composite(img, (x, y))
            dr.text((x, y + 132), name[8:], fill=(230, 230, 230, 255))
        sheet.save(sys.argv[sys.argv.index("--sheet") + 1])
    print(len(icons), "icons ->", OUT)


if __name__ == "__main__":
    main()
