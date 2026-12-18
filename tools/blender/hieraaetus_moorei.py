"""
Procedural Haast's eagle (Hieraaetus moorei, Pleistocene to about 1400 AD,
South Island of New Zealand) for map colonies.

The largest eagle known, females up to about 15 kg with a wingspan of 2.6-3 m:
relatively short, broad wings for flying between forest trees, a long tail, and
huge feet with tiger-sized talons with which it killed moa many times its own
weight. A massive, deep hooked bill. Shown soaring; dark brown plumage with a
paler, streaked head and breast, following reconstructions based on its closest
living relatives (the little and booted eagles).

Head, neck and body are one lofted shell (nh_b2_quaternary_kit.loft): a flat crown with a
brow over the eye, the forehead running into the deep lofted hooked bill, no ball head.
Broad fingered wings (nh_flight.make_wing + splayed primaries), a long rounded tail and the
huge yellow feet tucked under it. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/hieraaetus_moorei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HieraaetusMoorei.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b2_quaternary_kit as kit  # noqa: E402
import nh_birds_raptors_kit as rk  # noqa: E402

NAME = "HieraaetusMoorei"
BROWN = (0.22, 0.14, 0.08)
DARK = (0.10, 0.07, 0.05)
RUFOUS = (0.48, 0.32, 0.18)
BUFF = (0.70, 0.56, 0.38)
STREAK = (0.20, 0.12, 0.07)
HORN = (0.80, 0.72, 0.42)
CERE = (0.92, 0.78, 0.25)
YELLOW = (0.90, 0.74, 0.20)
TALON = (0.06, 0.05, 0.05)
IRIS = (0.55, 0.34, 0.10)

# head + neck + body: (y, centre z, half width, up, down), bill base -> tail root
BODY = [
    (-0.500, 0.040, 0.034, 0.040, 0.034),
    (-0.470, 0.044, 0.054, 0.054, 0.046),
    (-0.430, 0.042, 0.068, 0.062, 0.058),
    (-0.370, 0.034, 0.070, 0.062, 0.064),
    (-0.300, 0.022, 0.090, 0.070, 0.088),
    (-0.200, 0.006, 0.135, 0.090, 0.120),
    (-0.070, 0.000, 0.165, 0.100, 0.130),
    (0.080, 0.000, 0.150, 0.090, 0.110),
    (0.200, 0.004, 0.105, 0.064, 0.074),
    (0.290, 0.008, 0.070, 0.040, 0.044),
    (0.340, 0.010, 0.040, 0.022, 0.022),
]


def shell():
    return kit.loft([((0, y, z), hw, up, dn) for y, z, hw, up, dn in BODY], sides=30, sub=4)


def body_color(co, n):
    y, x, z = co.y, abs(co.x), co.z
    head = nh.smoothstep(-0.26, -0.34, y)
    below = nh.smoothstep(0.02, -0.06, z + 0.1 * x)
    col = nh.lerp(BROWN, nh.lerp(RUFOUS, BROWN, nh.smoothstep(-0.1, 0.2, y)), below)
    col = nh.lerp(col, nh.lerp(RUFOUS, BUFF, 0.4 * below), head)
    # streaks on the head, neck and breast
    if y < 0.05 and math.sin(x * 260 + y * 20) * math.sin(y * 140) > 0.35:
        col = nh.lerp(col, STREAK, 0.55)
    return rk.mottle(col, co, 0.1, 18)


def wing_color(t, c, top):
    if top:
        col = nh.lerp(BROWN, DARK, max(nh.smoothstep(0.55, 0.95, t), nh.smoothstep(0.6, 1.0, c)))
        return nh.lerp(col, RUFOUS, 0.35 * (1 - nh.smoothstep(0.0, 0.5, t)) * (1 - nh.smoothstep(0.1, 0.4, c)))
    col = nh.lerp(nh.lerp(RUFOUS, BROWN, 0.5), (0.42, 0.36, 0.30), nh.smoothstep(0.35, 0.6, c))
    if c > 0.4 and math.sin(t * 70) > 0.5:
        col = nh.lerp(col, DARK, 0.5)
    return nh.lerp(col, DARK, nh.smoothstep(0.75, 1.0, t) * 0.7)


def tail_color(co, n):
    u = (co.y - 0.25) / 0.45
    col = BROWN if n.z >= 0 else (0.40, 0.33, 0.26)
    if math.sin(u * 28) > 0.55:
        col = nh.lerp(col, DARK, 0.6)
    return nh.lerp(col, DARK, nh.smoothstep(0.85, 1.0, u) * 0.7)


def body(b):
    b.add(shell(), body_color)
    b.add(rk.tail_tube(0.24, 0.45, 0.085, 0.15, z=0.01, thickness=0.018, n=14), tail_color)


def details(mb):
    base = Vector((0, -0.475, 0.044))

    def bill_color(co, n):
        t = (base.y - co.y) / 0.125
        return nh.lerp(CERE, HORN, nh.smoothstep(0.12, 0.2, t)) if t < 0.8 else nh.lerp(HORN, (0.35, 0.3, 0.22), 0.6)
    mb.add(kit.bill(base, 0.125, 0.07, 0.044, hook=0.5, ridge=0.35, keel=0.3, taper=0.75), bill_color, alpha=nh.HORN_ALPHA)
    ref = shell()
    # eyes under the brow, looking forward
    kit.fix_eyes(mb, ref, (0.3, -0.455, 0.055), 0.016, BUFF, IRIS, lid=True, look=(0.25, 0.0))
    ref.free()
    # huge feet tucked under the tail, long talons
    rk.feet(mb, (0, 0.17, -0.09), YELLOW, claw=TALON, r=0.028, length=0.16, spread=0.06)
    # splayed primaries
    for sx in (-1, 1):
        rk.fingers(mb, sx, 1.22, -0.07, 0.17, 0.06, 7, 0.30,
                   lambda s: nh.lerp(BROWN, DARK, s), width=0.045, spread=42.0, droop=0.03)


WING = dict(
    leading=((0.0, -0.16), (0.3, -0.20), (0.6, -0.17), (1.0, -0.06)),
    chord=((0.0, 0.42), (0.35, 0.50), (0.65, 0.44), (0.85, 0.34), (1.0, 0.24)),
    dihedral=((0.0, 0.0), (0.4, 0.04), (1.0, 0.06)),
    thickness=((0.0, 0.06), (0.4, 0.035), (1.0, 0.012)),
    stations=24, chord_points=(0.0, 0.05, 0.13, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0),
)


def build():
    obj = rk.flier(NAME, body, wing_color, 1.22, WING, details, voxel=0.01, max_tris=9000, root_x=0.12)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
