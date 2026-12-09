"""
Procedural common swift (Apus apus) in flight.

A small, dark aerial bird that spends almost its whole life on the wing (it eats, drinks,
sleeps and mates in the air, and young birds may not land for nearly two years): a short
cigar-shaped body, long, narrow, scythe-shaped wings swept back from a short arm, and a short
forked tail. Sooty black-brown all over with a slightly paler flight-feather panel and a small
whitish throat patch; a tiny black bill over a very wide gape, deep-set dark eyes.

Usage:
  blender --background --python tools/blender/apus_apus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CommonSwift.fbx
Faces -Y, pivot at the body centre (flier).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "CommonSwift"
SOOT = (0.11, 0.095, 0.085)
SOOT_PALE = (0.24, 0.22, 0.20)
THROAT = (0.80, 0.78, 0.74)

H = Vector((0.0, -0.135, 0.012))
HR = (0.036, 0.040, 0.032)


def head_color(co, n):
    # the pale throat patch under the chin
    if co[2] < H.z - 0.012 and co[1] < H.y + 0.005 and abs(co[0]) < 0.022:
        return THROAT
    return SOOT


def body_color(co, n):
    return kit.mottle(SOOT, co, 0.12, 40)


def wing_color(t, c, top):
    col = nh.lerp(SOOT, SOOT_PALE, 0.5 * nh.smoothstep(0.3, 0.7, t) * nh.smoothstep(0.3, 0.6, c))
    if not top:
        col = nh.lerp(col, SOOT_PALE, 0.4)
    return col


def body(b):
    ys = [-0.12, -0.08, -0.02, 0.04, 0.09, 0.12]
    rs = [0.032, 0.040, 0.042, 0.036, 0.024, 0.014]
    b.add(nh.tube([(0, y, 0) for y in ys], rs, sides=16, scale_xy=(1.0, 0.85)), body_color)
    b.add(nh.ellipsoid(tuple(H), HR, subdivisions=4), head_color)
    b.add(kit.tail_panel(0.10, 0.085, 0.016, 0.042, fork=0.55, thickness=0.008), SOOT)


def details(mb):
    bm, _ = kit.hooked_bill(H + Vector((0, -0.036, -0.004)), 0.012, 0.012, 0.014, hook=0.6)
    mb.add(bm, (0.04, 0.04, 0.04), alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        at = H + Vector((sx * 0.026, -0.024, 0.006))
        nh.eye(mb, at, (sx * 0.85, -0.45, 0.15), 0.008, SOOT, iris=(0.08, 0.05, 0.03))


WING = dict(
    leading=((0.0, -0.045), (0.22, -0.055), (0.5, -0.025), (1.0, 0.20)),
    chord=((0.0, 0.10), (0.22, 0.085), (0.6, 0.055), (0.9, 0.025), (1.0, 0.006)),
    dihedral=((0.0, 0.0), (0.3, 0.008), (1.0, 0.0)),
    thickness=((0.0, 0.02), (0.3, 0.01), (1.0, 0.003)),
    stations=24,
)


def build():
    return kit.flier(NAME, body, wing_color, 0.42, WING, details, voxel=0.005, max_tris=4000, root_x=0.035)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
