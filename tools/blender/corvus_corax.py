"""
Procedural common raven (Corvus corax) soaring.

The largest songbird, about 63 cm long with a wingspan of up to 1.3 m: all glossy black
with a blue-purple sheen, a long, massive, slightly arched black bill with bristles over the
nostrils, shaggy throat feathers (hackles), long fingered wings (five splayed primaries) and
the long wedge-shaped tail that tells it from crows in flight. Dark brown eyes, black feet.

Usage:
  blender --background --python tools/blender/corvus_corax.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CommonRaven.fbx
Faces -Y, pivot at the body centre (flier).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "CommonRaven"
BLACK = (0.035, 0.035, 0.045)
GLOSS = (0.12, 0.12, 0.22)      # the blue-purple sheen on the upper side
UNDER = (0.06, 0.06, 0.07)
BILL = (0.05, 0.05, 0.055)

H = Vector((0.0, -0.275, 0.03))
HR = (0.05, 0.062, 0.05)


def sheen(co, n):
    col = nh.lerp(BLACK, GLOSS, 0.6 * nh.smoothstep(0.0, 0.9, n.z))
    return kit.mottle(col, co, 0.2, 25)


def head_color(co, n):
    return sheen(co, n)


def wing_color(t, c, top):
    if not top:
        return nh.lerp(UNDER, (0.16, 0.16, 0.17), 0.6 * nh.smoothstep(0.45, 0.8, c))
    col = nh.lerp(GLOSS, BLACK, nh.smoothstep(0.2, 0.9, t) * 0.7)
    return nh.lerp(col, BLACK, 0.5 * nh.smoothstep(0.6, 1.0, c))


def body(b):
    ys = [-0.23, -0.17, -0.07, 0.03, 0.12, 0.17]
    rs = [0.05, 0.075, 0.085, 0.078, 0.055, 0.035]
    zs = [0.02, 0.008, 0.0, 0.0, 0.006, 0.01]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.85)), sheen)
    b.add(nh.ellipsoid(tuple(H), HR, subdivisions=4), head_color)
    # shaggy throat hackles: a ragged bulge under the chin
    b.add(nh.ellipsoid(tuple(H + Vector((0, 0.03, -0.035))), (0.038, 0.05, 0.03), subdivisions=3,
                       deform=lambda u: 1.0 + 0.18 * math.sin(u.x * 30) * math.sin(u.y * 25)), BLACK)
    b.add(kit.tail_panel(0.13, 0.20, 0.035, 0.075, wedge=0.32, thickness=0.016, n=12), sheen)


def details(mb):
    # long, deep, slightly arched bill
    bm, _ = kit.hooked_bill(H + Vector((0, -0.05, -0.006)), 0.09, 0.048, 0.034, hook=0.35, droop=0.04)
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    # nasal bristles over the base of the bill
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(H + Vector((sx * 0.010, -0.066, 0.008))), (0.010, 0.022, 0.008), subdivisions=2),
               BLACK)
        at = H + Vector((sx * 0.037, -0.030, 0.014))
        nh.eye(mb, at, (sx * 0.85, -0.4, 0.2), 0.0095, BLACK, iris=(0.16, 0.09, 0.05))
    # five splayed primaries at each wing tip
    le = nh_flight.interp(WING["leading"], 1.0)
    te = le + nh_flight.interp(WING["chord"], 1.0)
    for side in (-1, 1):
        kit.fingers(mb, side, HALF, le - 0.02, te + 0.02, nh_flight.interp(WING["dihedral"], 1.0), 5, 0.17, lambda s: nh.lerp(BLACK, (0.02, 0.02, 0.025), s),
                    width=0.022, spread=34)
    kit.feet(mb, (0, 0.08, -0.06), (0.05, 0.05, 0.05), r=0.011, length=0.06, spread=0.025)


HALF = 0.52
WING = dict(
    leading=((0.0, -0.09), (0.45, -0.105), (0.8, -0.085), (1.0, -0.06)),
    chord=((0.0, 0.23), (0.45, 0.215), (0.8, 0.17), (1.0, 0.13)),
    dihedral=((0.0, 0.0), (0.45, 0.02), (1.0, 0.03)),
    thickness=((0.0, 0.04), (0.45, 0.022), (1.0, 0.008)),
    stations=18,
)


def build():
    return kit.flier(NAME, body, wing_color, HALF, WING, details, voxel=0.007, max_tris=6000, root_x=0.05)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
