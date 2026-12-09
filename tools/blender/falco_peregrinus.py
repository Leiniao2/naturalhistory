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

H = Vector((0.0, -0.215, 0.028))
HR = (0.038, 0.047, 0.040)
EYE_Z = H.z + 0.012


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
    if y > -0.10 and math.sin(y * 230 + abs(co[0]) * 40) > 0.35:
        return BAR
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


def body(b):
    ys = [-0.18, -0.13, -0.05, 0.03, 0.10, 0.14]
    rs = [0.040, 0.062, 0.070, 0.062, 0.042, 0.028]
    zs = [0.018, 0.008, 0.0, -0.002, 0.004, 0.008]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.85)), body_color)
    b.add(nh.ellipsoid(tuple(H), HR, subdivisions=4), head_color)
    b.add(kit.tail_panel(0.10, 0.15, 0.03, 0.05, z=0.006, thickness=0.014), tail_color)


def details(mb):
    bm, pts = kit.hooked_bill(H + Vector((0, -0.040, -0.004)), 0.032, 0.026, 0.020, hook=1.0)

    def bill_color(co, n):
        t = (H.y - 0.040 - co[1]) / 0.032
        return YELLOW if t < 0.18 else (BILL if t < 0.7 else (0.08, 0.08, 0.10))
    mb.add(bm, bill_color, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        at = H + Vector((sx * 0.029, -0.027, EYE_Z - H.z))
        kit.bird_eye(mb, at, (sx * 0.85, -0.45, 0.2), 0.0095, HOOD, iris=(0.12, 0.07, 0.04), ring=YELLOW, ring_r=1.15)
    kit.feet(mb, (0, 0.055, -0.045), YELLOW, r=0.009, length=0.05, spread=0.022)


WING = dict(
    leading=((0.0, -0.075), (0.3, -0.092), (0.6, -0.065), (1.0, 0.10)),
    chord=((0.0, 0.17), (0.3, 0.16), (0.6, 0.115), (0.85, 0.06), (1.0, 0.01)),
    dihedral=((0.0, 0.0), (0.4, 0.012), (1.0, -0.005)),
    thickness=((0.0, 0.032), (0.4, 0.018), (1.0, 0.004)),
    stations=30, chord_points=(0.0, 0.06, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0),
)


def build():
    return kit.flier(NAME, body, wing_color, 0.52, WING, details, voxel=0.006, max_tris=6000, root_x=0.045)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5), (180, -60)))
