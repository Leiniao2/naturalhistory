"""
Procedural Malagasy crowned eagle (Stephanoaetus mahery), extinct, gliding over the forest
canopy of Madagascar until it died out around 500 years ago.

A huge forest eagle, close kin to the living African crowned eagle, with powerful yellow
legs and massive talons built for snatching lemurs from the branches; subfossil lemur
bones bear puncture marks that match its claws, and living lemurs still give the alarm call
for a bird of prey when a model eagle is flown over them. Short, broad, rounded wings for
manoeuvring among trees; a dark grey-brown back and upperwings, a short, bushy black crest,
a rufous-chestnut wash over the breast and underwing coverts, and a black-and-white barred
belly and thighs. Shown gliding, feet tucked forward under the body.

Built on harpia_harpyja.py's raptor loft (nh_birds_raptors_kit.flier), rescaled and
recoloured for a crowned eagle's shorter tail and rufous wash.

Usage:
  blender --background --python tools/blender/stephanoaetus_mahery.py -- [--render out.png]

Output: Assets/Resources/Models/Species/StephanoaetusMahery.fbx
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

NAME = "StephanoaetusMahery"
SLATE = (0.17, 0.14, 0.11)
SLATE_EDGE = (0.28, 0.23, 0.18)
GREY_HEAD = (0.48, 0.42, 0.36)
CREST = (0.07, 0.06, 0.05)
RUFOUS = (0.52, 0.27, 0.14)
WHITE = (0.90, 0.88, 0.82)
BAR = (0.10, 0.08, 0.07)
TAIL_BAND = (0.42, 0.37, 0.32)
YELLOW = (0.92, 0.74, 0.16)
TALON = (0.04, 0.04, 0.04)

H = Vector((0.0, -0.31, 0.04))
HR = (0.062, 0.071, 0.062)
HALF = 0.80


def body_color(co, n):
    y = co[1]
    if n.z > 0.1:
        return kit.mottle(SLATE, co, 0.22, 18)
    # under: rufous-chestnut chest and underwing coverts, black-and-white barred belly/thighs
    if y < -0.14:
        return kit.mottle(RUFOUS, co, 0.12, 22)
    c = WHITE
    if y > 0.02 and math.sin(y * 110) > 0.5:
        c = nh.lerp(c, BAR, 0.65)
    return c


def head_color(co, n):
    d = ((abs(co[0]) - 0.05) ** 2 + (co[1] + 0.342) ** 2 * 0.6 + (co[2] - 0.05) ** 2) ** 0.5
    c = nh.lerp((0.36, 0.31, 0.26), GREY_HEAD, nh.smoothstep(0.018, 0.032, d))
    return kit.mottle(c, co, 0.08, 30)


# head + neck + body as one loft (no ball head): (y, centre z, half width, up, down)
TRUNK = [
    (-0.378, 0.034, 0.025, 0.028, 0.026),
    (-0.364, 0.036, 0.044, 0.040, 0.041),
    (-0.340, 0.036, 0.059, 0.049, 0.055),
    (-0.312, 0.034, 0.064, 0.053, 0.061),
    (-0.279, 0.028, 0.068, 0.053, 0.070),
    (-0.236, 0.019, 0.080, 0.066, 0.090),
    (-0.189, 0.008, 0.104, 0.085, 0.102),
    (-0.113, 0.000, 0.118, 0.095, 0.104),
    (-0.019, -0.002, 0.113, 0.090, 0.095),
    (0.076, 0.000, 0.094, 0.076, 0.076),
    (0.151, 0.006, 0.066, 0.047, 0.047),
    (0.198, 0.010, 0.042, 0.028, 0.028),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=28, sub=4)


def trunk_color(co, n):
    return nh.lerp(body_color(co, n), head_color(co, n), nh.smoothstep(-0.226, -0.274, co[1]))


def tail_color(co, n):
    y = co[1]
    band = math.sin((y - 0.14) * 2 * math.pi / 0.08)
    c = TAIL_BAND if band > 0.55 else BAR
    if n.z < 0 and band > 0.3:
        c = (0.72, 0.70, 0.66)
    return c


def wing_color(t, c, top):
    if top:
        col = nh.lerp(SLATE, SLATE_EDGE, 0.5 * nh.smoothstep(0.3, 0.7, c))
        if c > 0.55 and math.sin(t * 60) > 0.7:
            col = nh.lerp(col, (0.33, 0.27, 0.21), 0.5)
        return col
    if c < 0.5:   # rufous coverts, barred dark
        return BAR if math.sin(t * 70 + c * 20) > 0.55 else RUFOUS
    return BAR if math.sin(c * 60) > 0.2 else (0.68, 0.64, 0.58)


def body(b):
    b.add(trunk(), trunk_color)
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.052, 0.019, -0.066), (0.042, 0.075, 0.042), subdivisions=3), body_color)
    b.add(kit.tail_tube(0.149, 0.255, 0.046, 0.088, thickness=0.016), tail_color)


def details(mb):
    mb.add(qk.bill((0, -0.370, 0.034), 0.054, 0.050, 0.035, hook=0.68, ridge=0.35, keel=0.3, taper=0.6),
           lambda co, n: (0.18, 0.16, 0.15) if co[1] > -0.401 else TALON, alpha=nh.HORN_ALPHA)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.28, -0.353, 0.047), 0.0142, GREY_HEAD, (0.42, 0.22, 0.08), ring=(0.26, 0.24, 0.21), ring_r=1.2)
    ref.free()
    # short, bushy double crest, standing up off the crown (more upright than the harpy's long fan)
    for sx in (-1, 1):
        for k in range(3):
            base = H + Vector((sx * (0.010 + 0.007 * k), 0.006 + 0.010 * k, 0.044 - 0.003 * k))
            tip = base + Vector((sx * (0.012 + 0.006 * k), 0.028 + 0.012 * k, 0.062 - 0.006 * k))
            mid = base.lerp(tip, 0.5) + Vector((0, -0.004, 0.018))
            mb.add(nh.tube([tuple(base), tuple(mid), tuple(tip)], [0.012, 0.010, 0.0], sides=6,
                           scale_xy=(1.0, 0.4)), CREST)
    for sx in (-1, 1):
        a = Vector((sx * 0.052, 0.028, -0.085))
        b_ = a + Vector((sx * 0.005, -0.047, -0.047))
        mb.add(nh.tube([tuple(a), tuple(b_)], [0.0205, 0.0185], sides=10), YELLOW)
        for k, (dx, dy) in enumerate(((-0.019, -0.033), (0.0, -0.038), (0.019, -0.033), (0.0, 0.028))):
            q = b_ + Vector((sx * dx, dy, -0.011))
            mb.add(nh.tube([tuple(b_), tuple(q)], [0.0105, 0.0085], sides=6), YELLOW)
            mb.add(nh.tube([tuple(q), tuple(q + Vector((0, dy * 0.5, -0.024)))], [0.0085, 0.0], sides=6), TALON)
    le = nh_flight.interp(WING["leading"], 1.0)
    te = le + nh_flight.interp(WING["chord"], 1.0)
    for side in (-1, 1):
        kit.fingers(mb, side, HALF, le - 0.02, te + 0.02, nh_flight.interp(WING["dihedral"], 1.0), 6, 0.12,
                    lambda s: nh.lerp(SLATE, BAR, s), width=0.024, spread=42)


WING = dict(
    leading=((0.0, -0.11), (0.45, -0.14), (0.8, -0.11), (1.0, -0.075)),
    chord=((0.0, 0.32), (0.45, 0.34), (0.8, 0.28), (1.0, 0.20)),
    dihedral=((0.0, 0.0), (0.45, 0.015), (1.0, 0.02)),
    thickness=((0.0, 0.047), (0.45, 0.026), (1.0, 0.009)),
    stations=24, chord_points=(0.0, 0.06, 0.15, 0.3, 0.45, 0.55, 0.7, 0.85, 1.0),
)


def build():
    return kit.flier(NAME, body, wing_color, HALF, WING, details, voxel=0.0075, max_tris=7000, root_x=0.065)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5), (180, -60)))
