"""
Procedural giant oarfish (Regalecus glesne; deep water of all warm and temperate oceans) for
the map.

The longest bony fish, usually 3-8 m (reported to 11 m): a ribbon-like, strongly compressed
silvery body, tapering slowly to the tail, marked with dark bluish-grey wavy streaks and
spots; a bright red dorsal fin running the whole length of the back, rising over the small
head in a crest of long red rays (often with little membrane flags); the pelvic fins two long
red rays ending in paddle-like tips (the "oars"); a big silvery eye and a small, oblique,
toothless mouth.

Built with nh_fish.body (side-view outline functions) for the thin ribbon, swims with a body
wave (species.json mapUndulate). Pivot at the body centre, facing -Y.

Usage:
  blender --background --python tools/blender/regalecus_glesne.py -- [--quality --detail scales] [--render out.png]

Output: Assets/Resources/Models/Species/RegalecusGlesne.fbx (Swim).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_tl_open_kit as kit  # noqa: E402

NAME = "RegalecusGlesne"
SILVER = (0.74, 0.76, 0.80)
SILVER_BLUE = (0.52, 0.58, 0.68)
STREAK = (0.10, 0.12, 0.19)
RED = (0.82, 0.10, 0.08)
RED_DK = (0.55, 0.05, 0.05)

Y0, Y1 = -1.0, 1.0   # snout, tail tip


def half_height(y):
    t = (y - Y0) / (Y1 - Y0)
    head = math.sqrt(max(0.0, min(1.0, (y - Y0) / 0.07)))      # blunt head
    body = 0.058 * (1.0 - 0.72 * t ** 1.3)                      # slow taper to the tail
    return max(0.002, body * head)


def top(y):
    return half_height(y)


def bot(y):
    return -half_height(y)


def width(y):
    return 0.36 * half_height(y) + 0.003


def paint(co):
    y, z = co.y, co.z
    hh = max(1e-4, half_height(y))
    s = z / hh
    c = nh.lerp(SILVER, SILVER_BLUE, nh.smoothstep(0.2, 0.9, s))
    # short, wavy oblique dark streaks and spots on the flank
    if y > Y0 + 0.10:
        w = (y * 28.0 + 0.9 * s + 0.6 * noise.noise(Vector((y * 6.0, s, 3.0)))) % 1.0
        gate = noise.noise(Vector((y * 11.0, s * 1.5, 7.0)))
        if w < 0.16 and gate > -0.15 and abs(s) < 0.85:
            c = STREAK
    if y < Y0 + 0.06 and -0.35 < s < -0.05:   # mouth line
        c = nh.lerp(c, STREAK, 0.7)
    return c


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, Y0, Y1, paint, stations=140, ring=14)

    # red dorsal fin along the whole back
    base, tip = [], []
    n = 70
    for i in range(n):
        t = i / (n - 1)
        y = -0.90 + (Y1 - 0.02 + 0.90) * t
        z = top(y) - 0.004
        h = 0.040 * (1.0 - 0.50 * t) + 0.004 * math.sin(y * 90.0) ** 2
        base.append((0, y, z))
        tip.append((0, y + 0.01, z + h))
    kit.fin(mb, base, tip, lambda co, nn: nh.lerp(RED, RED_DK, 0.3 + 0.3 * math.sin(co.y * 140.0)),
            thickness=0.007, nv=2, n=n)

    # the crest: long red rays rising up and back over the head, with small membrane flags
    for k in range(8):
        y = -0.955 + 0.014 * k
        root = Vector((0, y, top(y) - 0.004))
        length = 0.24 - 0.018 * k
        ang = math.radians(62 - 5 * k)
        tipp = root + Vector((0, math.cos(ang), math.sin(ang))) * length
        mid = root.lerp(tipp, 0.5) + Vector((0, -0.01, 0.012))
        mb.add(nh.tube([root, mid, tipp], [0.006, 0.0045, 0.0015], sides=5), RED)
        mb.add(nh.ellipsoid(tuple(root.lerp(tipp, 0.80)), (0.002, 0.010, 0.006), subdivisions=1), RED_DK)
    # a membrane joining the bases of the crest rays
    kit.fin(mb, [(0, -0.955, top(-0.955) - 0.004), (0, -0.86, top(-0.86) - 0.004)],
            [(0, -0.90, top(-0.955) + 0.07), (0, -0.84, top(-0.86) + 0.03)], RED, thickness=0.004, nv=2, n=6)

    # pelvic "oars": a long red ray each side, ending in a paddle
    for sx in (1, -1):
        root = Vector((sx * 0.010, -0.905, bot(-0.905) + 0.006))
        mid = root + Vector((sx * 0.035, 0.10, -0.08))
        tipp = root + Vector((sx * 0.055, 0.26, -0.13))
        mb.add(nh.tube([root, mid, tipp], [0.006, 0.005, 0.004], sides=6), RED)
        mb.add(nh.ellipsoid(tuple(tipp + Vector((0, 0.018, -0.006))), (0.008, 0.032, 0.016), subdivisions=2), RED)
        # small pectoral fin low behind the head
        kit.fin(mb, [(sx * 0.012, -0.925, -0.012), (sx * 0.012, -0.915, -0.020)],
                [(sx * 0.030, -0.885, -0.020), (sx * 0.028, -0.885, -0.026)], RED_DK, thickness=0.004, side=1, nv=2, n=4)

    # big silvery eye
    ey, ez = -0.965, 0.006
    ex = fish.surface_x(top, bot, width, ey, ez)
    fish.eyes(mb, ey, ez, ex, 0.011, (0.80, 0.80, 0.84))

    obj = mb.to_object(NAME, roughness=0.4)
    cc.centre(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
