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
import nh_b2_quaternary_kit as qk  # noqa: E402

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


# head + neck + body as one loft (no ball head): flat crown sloping into the culmen, the shaggy
# throat hackles as a fuller underside; (y, centre z, half width, up, down)
TRUNK = [
    (-0.325, 0.028, 0.018, 0.022, 0.020),
    (-0.310, 0.031, 0.028, 0.031, 0.029),
    (-0.290, 0.032, 0.039, 0.038, 0.039),
    (-0.265, 0.030, 0.045, 0.042, 0.047),
    (-0.240, 0.024, 0.050, 0.043, 0.056),
    (-0.205, 0.014, 0.060, 0.051, 0.068),
    (-0.160, 0.006, 0.075, 0.063, 0.074),
    (-0.070, 0.000, 0.085, 0.071, 0.072),
    (0.030, 0.000, 0.078, 0.066, 0.066),
    (0.120, 0.006, 0.055, 0.046, 0.046),
    (0.170, 0.010, 0.035, 0.030, 0.030),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=26, sub=4)


def body(b):
    b.add(trunk(), sheen)
    # shaggy throat hackles: a ragged fringe under the chin
    b.add(nh.ellipsoid((0, -0.235, -0.018), (0.034, 0.045, 0.024), subdivisions=3,
                       deform=lambda u: 1.0 + 0.2 * math.sin(u.x * 30) * math.sin(u.y * 25)), BLACK)
    b.add(kit.tail_panel(0.13, 0.20, 0.035, 0.075, wedge=0.32, thickness=0.016, n=12), sheen)


def details(mb):
    # long, deep, slightly arched bill
    mb.add(qk.bill((0, -0.318, 0.028), 0.082, 0.044, 0.026, hook=0.1, droop=0.006, ridge=0.35, keel=0.3,
                   taper=0.85), BILL, alpha=nh.HORN_ALPHA)
    # nasal bristles lying forward over the base of the bill
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * 0.008, -0.334, 0.040), (0.008, 0.02, 0.0045), subdivisions=2), BLACK)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.2, -0.293, 0.044), 0.0095, BLACK, (0.08, 0.05, 0.035), ring=(0.05, 0.05, 0.06), ring_r=1.15)
    ref.free()
    # five splayed primaries at each wing tip
    le = nh_flight.interp(WING["leading"], 1.0)
    te = le + nh_flight.interp(WING["chord"], 1.0)
    for side in (-1, 1):
        kit.fingers(mb, side, HALF, le - 0.02, te + 0.02, nh_flight.interp(WING["dihedral"], 1.0), 5, 0.17, lambda s: nh.lerp(BLACK, (0.02, 0.02, 0.025), s),
                    width=0.022, spread=34)
    kit.feet(mb, (0, 0.08, -0.06), (0.05, 0.05, 0.05), r=0.011, length=0.06, spread=0.025)


HALF = 0.62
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
