"""
Procedural peregrine falcon (Falco peregrinus) in a fast glide, wings spread.

A crow-sized falcon, the fastest animal alive (over 300 km/h in its hunting stoop): long,
narrow, sharply pointed wings, a compact muscular body and a medium tail. Adult plumage:
slate blue-grey above, darkest at the wing tips; a black hood with the thick black "moustache"
stripe below the eye on a white cheek and throat; white to buff underparts finely barred black;
pale underwing closely barred grey. Yellow cere, eye-ring and feet; a short, strongly hooked,
blue-grey bill with a dark tip.

Usage:
  blender --background --python tools/blender/falco_peregrinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PeregrineFalcon.fbx
Faces -Y, pivot at the body centre (flier).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

NAME = "PeregrineFalcon"
SLATE = (0.40, 0.46, 0.55)
SLATE_DARK = (0.14, 0.16, 0.20)
SLATE_PALE = (0.55, 0.60, 0.67)
HOOD = (0.07, 0.07, 0.09)
WHITE = (0.93, 0.91, 0.86)
BUFF = (0.88, 0.80, 0.68)
BAR = (0.22, 0.22, 0.25)
YELLOW = (0.98, 0.78, 0.10)
BILL = (0.42, 0.46, 0.55)

H = Vector((0.0, -0.222, 0.024))
HR = (0.038, 0.047, 0.040)
EYE_Z = H.z + 0.008


def head_color(co, n):
    x, y, z = abs(co[0]), co[1], co[2]
    if z > EYE_Z - 0.004 or (y > H.y + 0.015 and z > H.z - 0.02):
        return HOOD
    # the moustache: a broad black wedge from under the eye down the cheek
    if x > 0.018 and abs(y - (H.y - 0.004) - (EYE_Z - z) * 0.25) < 0.014 and z > H.z - 0.045:
        return HOOD
    return WHITE


def body_color(co, n):
    y = co[1]
    if n.z > -0.15:
        return kit.mottle(SLATE if y > -0.12 else SLATE_DARK, co, 0.12, 30)
    base = nh.lerp(WHITE, BUFF, nh.smoothstep(-0.12, 0.05, y))
    if y > -0.12 and math.sin(y * 420 + abs(co[0]) * 60) > 0.55:
        return nh.lerp(base, BAR, 0.45)
    return base


def tail_color(co, n):
    y = co[1]
    c = SLATE if n.z >= 0 else (0.62, 0.64, 0.66)
    if math.sin(y * 160) > 0.6:
        c = nh.lerp(c, SLATE_DARK, 0.7)
    return nh.lerp(c, SLATE_DARK, nh.smoothstep(0.22, 0.26, y))


def wing_color(t, c, top):
    if top:
        col = nh.lerp(SLATE, SLATE_DARK, nh.smoothstep(0.35, 0.85, t))
        col = nh.lerp(col, SLATE_PALE, 0.35 * (1 - nh.smoothstep(0.0, 0.5, t)) * nh.smoothstep(0.1, 0.4, c))
        return nh.lerp(col, (0.05, 0.05, 0.06), 0.4 * nh.smoothstep(0.85, 1.0, c))
    col = nh.lerp((0.80, 0.79, 0.76), (0.55, 0.56, 0.60), nh.smoothstep(0.5, 1.0, t))
    if math.sin(t * 95 + c * 8) > 0.25:
        col = nh.lerp(col, BAR, 0.55)
    return col


# head + neck + body as one loft (no ball head): (y, centre z, half width, up, down)
TRUNK = [
    (-0.252, 0.024, 0.015, 0.016, 0.015),
    (-0.241, 0.026, 0.024, 0.025, 0.023),
    (-0.226, 0.027, 0.031, 0.031, 0.030),
    (-0.205, 0.025, 0.035, 0.033, 0.037),
    (-0.182, 0.019, 0.040, 0.034, 0.044),
    (-0.150, 0.012, 0.053, 0.045, 0.056),
    (-0.110, 0.004, 0.066, 0.056, 0.066),
    (-0.050, 0.000, 0.070, 0.058, 0.068),
    (0.030, -0.002, 0.062, 0.052, 0.058),
    (0.100, 0.004, 0.042, 0.035, 0.040),
    (0.145, 0.008, 0.026, 0.022, 0.024),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=26, sub=4)


def trunk_color(co, n):
    w = nh.smoothstep(-0.15, -0.175, co[1])
    return nh.lerp(body_color(co, n), head_color(co, n), w)


def body(b):
    b.add(trunk(), trunk_color)
    b.add(kit.tail_panel(0.10, 0.15, 0.03, 0.05, z=0.006, thickness=0.014), tail_color)


def details(mb):
    base = Vector((0, -0.246, 0.024))

    def bill_color(co, n):
        t = (base.y - co[1]) / 0.028
        return YELLOW if t < 0.2 else (BILL if t < 0.7 else (0.08, 0.08, 0.10))
    mb.add(qk.bill(base, 0.028, 0.023, 0.018, hook=0.75, ridge=0.3, keel=0.25, taper=0.6), bill_color,
           alpha=nh.HORN_ALPHA)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.2, -0.228, 0.035), 0.0105, HOOD, (0.10, 0.06, 0.035), ring=YELLOW, ring_r=1.22)
    ref.free()
    kit.feet(mb, (0, 0.055, -0.045), YELLOW, r=0.009, length=0.05, spread=0.022)


WING = dict(
    leading=((0.0, -0.075), (0.3, -0.092), (0.6, -0.07), (1.0, 0.05)),
    chord=((0.0, 0.17), (0.3, 0.16), (0.6, 0.115), (0.85, 0.06), (1.0, 0.01)),
    dihedral=((0.0, 0.0), (0.4, 0.012), (1.0, -0.005)),
    thickness=((0.0, 0.032), (0.4, 0.018), (1.0, 0.004)),
    stations=30, chord_points=(0.0, 0.06, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0),
)


def build():
    return kit.flier(NAME, body, wing_color, 0.52, WING, details, voxel=0.006, max_tris=6000, root_x=0.045)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5), (180, -60)))
