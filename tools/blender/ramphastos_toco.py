"""
Procedural toco toucan (Ramphastos toco) in flight.

The largest toucan, about 60 cm long, a third of it the enormous bill: 19 cm long but light,
a horny shell over a honeycomb of bone, bright orange with a redder ridge, a black base line and
a big black oval spot at the tip, its edges serrated. Black body and wings, a white throat and
bib, white uppertail coverts and red undertail coverts, a squared black tail. Bare orange skin
around the eye inside a blue eye-ring. Short, rounded wings: toucans fly in short undulating
glides between trees.

Usage:
  blender --background --python tools/blender/ramphastos_toco.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TocoToucan.fbx
Faces -Y, pivot at the body centre (flier).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "TocoToucan"
BLACK = (0.03, 0.03, 0.035)
WHITE = (0.96, 0.95, 0.90)
CREAMY = (0.98, 0.92, 0.70)
RED = (0.85, 0.06, 0.04)
ORANGE = (1.00, 0.50, 0.05)
ORANGE_RED = (0.95, 0.28, 0.04)
SKIN = (1.00, 0.55, 0.10)
BLUE = (0.15, 0.35, 0.85)

H = Vector((0.0, -0.205, 0.03))
HR = (0.05, 0.058, 0.052)
BILL_LEN = 0.25


def head_color(co, n):
    x, y, z = abs(co[0]), co[1], co[2]
    # white bib: throat and cheeks below the eye, the front of the head
    if z < H.z + 0.008 and y < H.y + 0.03:
        return nh.lerp(WHITE, CREAMY, 0.4 * nh.smoothstep(H.z + 0.0, H.z - 0.05, z))
    return BLACK


def body_color(co, n):
    y, z = co[1], co[2]
    if y < -0.13 and n.z < 0.3:     # the bib runs onto the upper breast
        return WHITE
    if n.z < -0.3 and y > 0.07:     # red undertail coverts
        return RED
    if n.z > 0.3 and y > 0.10:      # white uppertail coverts
        return WHITE
    return kit.mottle(BLACK, co, 0.2, 25)


def wing_color(t, c, top):
    return nh.lerp(BLACK, (0.08, 0.08, 0.09), 0.5 * nh.smoothstep(0.5, 1.0, c))


def body(b):
    ys = [-0.17, -0.12, -0.04, 0.04, 0.11, 0.15]
    rs = [0.048, 0.065, 0.072, 0.066, 0.048, 0.03]
    zs = [0.015, 0.006, 0.0, 0.0, 0.004, 0.008]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.9)), body_color)
    b.add(nh.ellipsoid(tuple(H), HR, subdivisions=4), head_color)
    b.add(kit.tail_tube(0.13, 0.20, 0.035, 0.05, thickness=0.016), BLACK)


def bill_color(co, n):
    t = (H.y - 0.045 - co[1]) / BILL_LEN
    if t < 0.04:
        return BLACK                                  # the thin black line at the base
    if t > 0.80:
        return BLACK                                  # the black spot at the tip
    col = nh.lerp(ORANGE, ORANGE_RED, nh.smoothstep(0.3, 0.8, t))
    if co[2] > H.z + 0.02 - bill_drop(min(max(t, 0.0), 1.0)) - t * 0.03:  # the redder ridge, along the arch
        col = nh.lerp(col, (0.90, 0.20, 0.03), 0.6)
    return col


ARCH, HOOK = 0.24, 0.05


def bill_drop(t):
    """How far the bill's centre line has dropped below its base at t (0 base .. 1 tip)."""
    return ARCH * BILL_LEN * t ** 1.6 + HOOK * BILL_LEN * nh.smoothstep(0.75, 1.0, t)


def arched_bill(base, length, r0, r1, n=16):
    """The toco's bill: its ridge arches down evenly from the forehead to the tip (a steady
    curve, not a straight cone that droops at the end), staying deep for most of its length,
    with the tip hooked down a little more."""
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        pts.append(tuple(base + Vector((0, -length * t * (1 - 0.06 * t), -bill_drop(t)))))
        rr.append(r0 + (r1 - r0) * t ** 1.35)
    return nh.tube(pts, rr, sides=12, scale_xy=(0.5, 1.0))


def details(mb):
    bm = arched_bill(H + Vector((0, -0.045, 0.004)), BILL_LEN, 0.054, 0.010)
    mb.add(bm, bill_color, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        at = H + Vector((sx * 0.036, -0.026, 0.014))
        # bare orange skin round the eye, ringed with blue
        mb.add(nh.ellipsoid(tuple(at + Vector((sx * -0.006, 0, 0))), (0.012, 0.024, 0.02), subdivisions=2), SKIN)
        kit.bird_eye(mb, at + Vector((sx * 0.004, 0, 0)), (sx * 0.85, -0.4, 0.2), 0.008, BLUE,
                     iris=(0.10, 0.18, 0.30), ring=BLUE, ring_r=1.35)
    kit.feet(mb, (0, 0.06, -0.05), (0.25, 0.35, 0.60), r=0.009, length=0.05, spread=0.02)


WING = dict(
    leading=((0.0, -0.08), (0.45, -0.09), (0.8, -0.06), (1.0, 0.02)),
    chord=((0.0, 0.18), (0.45, 0.18), (0.8, 0.14), (1.0, 0.06)),
    dihedral=((0.0, 0.0), (0.45, 0.015), (1.0, 0.01)),
    thickness=((0.0, 0.035), (0.45, 0.02), (1.0, 0.006)),
    stations=16,
)


def build():
    return kit.flier(NAME, body, wing_color, 0.40, WING, details, voxel=0.006, max_tris=6000, root_x=0.05)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
