"""
Procedural harpy eagle (Harpia harpyja) gliding over the canopy.

One of the largest and most powerful eagles, about 1 m long with a 2 m wingspan; females
weigh up to 9 kg. Short, broad, rounded wings for flying among rainforest trees, a long tail,
and the biggest talons of any living eagle (up to 13 cm) on massive yellow legs thick as a
child's wrist. A pale grey head with a split double crest of long dark feathers, a broad black
band across the chest, white belly; slate-black back and upper wings. The underwing is white,
barred black on the coverts and flight feathers; the long tail is black with three pale grey
bands. A heavy black hooked bill. Shown gliding, feet tucked forward under the body.

Usage:
  blender --background --python tools/blender/harpia_harpyja.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HarpyEagle.fbx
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

NAME = "HarpyEagle"
SLATE = (0.10, 0.10, 0.11)
SLATE_EDGE = (0.22, 0.22, 0.24)
GREY_HEAD = (0.56, 0.56, 0.57)
CREST = (0.22, 0.22, 0.24)
WHITE = (0.93, 0.92, 0.89)
BAR = (0.07, 0.07, 0.08)
TAIL_BAND = (0.55, 0.55, 0.56)
YELLOW = (0.95, 0.78, 0.18)
TALON = (0.05, 0.05, 0.05)

H = Vector((0.0, -0.33, 0.04))
HR = (0.065, 0.075, 0.066)
HALF = 0.84


def body_color(co, n):
    y = co[1]
    if n.z > 0.1:
        return kit.mottle(SLATE, co, 0.25, 18)
    # under: black chest band, white belly with faint thigh barring
    if y < -0.17:
        return BAR
    c = WHITE
    if y > 0.0 and abs(co[0]) > 0.04 and math.sin(y * 120) > 0.55:
        c = nh.lerp(c, BAR, 0.6)
    return c


def head_color(co, n):
    # grey head, a darker grey facial disc round each eye
    d = ((abs(co[0]) - 0.05) ** 2 + (co[1] + 0.362) ** 2 * 0.6 + (co[2] - 0.05) ** 2) ** 0.5
    c = nh.lerp((0.40, 0.40, 0.41), GREY_HEAD, nh.smoothstep(0.018, 0.032, d))
    return kit.mottle(c, co, 0.08, 30)


# head + neck + body as one loft (no ball head): (y, centre z, half width, up, down)
TRUNK = [
    (-0.400, 0.036, 0.026, 0.030, 0.028),
    (-0.385, 0.038, 0.046, 0.042, 0.043),
    (-0.360, 0.038, 0.062, 0.052, 0.058),
    (-0.330, 0.036, 0.068, 0.056, 0.064),
    (-0.295, 0.030, 0.072, 0.056, 0.074),
    (-0.250, 0.020, 0.085, 0.070, 0.095),
    (-0.200, 0.008, 0.110, 0.090, 0.108),
    (-0.120, 0.000, 0.125, 0.100, 0.110),
    (-0.020, -0.002, 0.120, 0.095, 0.100),
    (0.080, 0.000, 0.100, 0.080, 0.080),
    (0.160, 0.006, 0.070, 0.050, 0.050),
    (0.210, 0.010, 0.045, 0.030, 0.030),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=28, sub=4)


def trunk_color(co, n):
    return nh.lerp(body_color(co, n), head_color(co, n), nh.smoothstep(-0.24, -0.29, co[1]))


def tail_color(co, n):
    y = co[1]
    band = math.sin((y - 0.15) * 2 * math.pi / 0.085)
    c = TAIL_BAND if band > 0.55 else BAR
    if n.z < 0 and band > 0.3:
        c = (0.80, 0.80, 0.80)
    return c


def wing_color(t, c, top):
    if top:
        col = nh.lerp(SLATE, SLATE_EDGE, 0.5 * nh.smoothstep(0.3, 0.7, c))
        if c > 0.55 and math.sin(t * 60) > 0.7:
            col = nh.lerp(col, (0.30, 0.30, 0.31), 0.5)
        return col
    if c < 0.5:   # white coverts, barred black
        return BAR if math.sin(t * 70 + c * 20) > 0.55 else WHITE
    return BAR if math.sin(c * 60) > 0.2 else (0.78, 0.78, 0.78)


def body(b):
    b.add(trunk(), trunk_color)
    # feathered "trousers" over the thighs
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.055, 0.02, -0.07), (0.045, 0.08, 0.045), subdivisions=3), body_color)
    b.add(kit.tail_tube(0.16, 0.30, 0.05, 0.10, thickness=0.018), tail_color)


def details(mb):
    mb.add(qk.bill((0, -0.392, 0.036), 0.058, 0.054, 0.038, hook=0.65, ridge=0.35, keel=0.3, taper=0.6),
           lambda co, n: (0.20, 0.20, 0.22) if co[1] > -0.425 else TALON, alpha=nh.HORN_ALPHA)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.3, -0.374, 0.05), 0.015, GREY_HEAD, (0.10, 0.07, 0.05), ring=(0.30, 0.30, 0.31), ring_r=1.2)
    ref.free()
    # the split double crest: two fans of long dark feathers raised behind the head
    for sx in (-1, 1):
        for k in range(4):
            # the split crest lies back along the nape (raised only in display)
            base = H + Vector((sx * (0.016 + 0.008 * k), 0.015 + 0.012 * k, 0.045 - 0.004 * k))
            tip = base + Vector((sx * (0.022 + 0.008 * k), 0.10 + 0.012 * k, 0.035 - 0.008 * k))
            mid = base.lerp(tip, 0.55) + Vector((0, 0, 0.012))
            mb.add(nh.tube([tuple(base), tuple(mid), tuple(tip)], [0.013, 0.011, 0.0], sides=6,
                           scale_xy=(1.0, 0.35)), (0.12, 0.12, 0.13))
    # massive yellow legs held forward under the belly, talons curled
    for sx in (-1, 1):
        a = Vector((sx * 0.055, 0.03, -0.09))
        b_ = a + Vector((sx * 0.005, -0.05, -0.05))
        mb.add(nh.tube([tuple(a), tuple(b_)], [0.022, 0.02], sides=10), YELLOW)
        for k, (dx, dy) in enumerate(((-0.02, -0.035), (0.0, -0.04), (0.02, -0.035), (0.0, 0.03))):
            q = b_ + Vector((sx * dx, dy, -0.012))
            mb.add(nh.tube([tuple(b_), tuple(q)], [0.011, 0.009], sides=6), YELLOW)
            mb.add(nh.tube([tuple(q), tuple(q + Vector((0, dy * 0.5, -0.025)))], [0.009, 0.0], sides=6), TALON)
    le = nh_flight.interp(WING["leading"], 1.0)
    te = le + nh_flight.interp(WING["chord"], 1.0)
    for side in (-1, 1):
        kit.fingers(mb, side, HALF, le - 0.02, te + 0.02, nh_flight.interp(WING["dihedral"], 1.0), 6, 0.13,
                    lambda s: nh.lerp(SLATE, BAR, s), width=0.026, spread=42)


WING = dict(
    leading=((0.0, -0.12), (0.45, -0.15), (0.8, -0.12), (1.0, -0.08)),
    chord=((0.0, 0.34), (0.45, 0.36), (0.8, 0.30), (1.0, 0.22)),
    dihedral=((0.0, 0.0), (0.45, 0.015), (1.0, 0.02)),
    thickness=((0.0, 0.05), (0.45, 0.028), (1.0, 0.01)),
    stations=24, chord_points=(0.0, 0.06, 0.15, 0.3, 0.45, 0.55, 0.7, 0.85, 1.0),
)


def build():
    return kit.flier(NAME, body, wing_color, HALF, WING, details, voxel=0.008, max_tris=7000, root_x=0.07)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5), (180, -60)))
