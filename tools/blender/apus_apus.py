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
import nh_b2_quaternary_kit as qk  # noqa: E402

NAME = "CommonSwift"
SOOT = (0.11, 0.095, 0.085)
SOOT_PALE = (0.24, 0.22, 0.20)
THROAT = (0.80, 0.78, 0.74)

H = Vector((0.0, -0.135, 0.012))
HR = (0.036, 0.040, 0.032)


def head_color(co, n):
    # the pale throat patch under the chin
    if co[2] < H.z - 0.008 and co[1] < H.y + 0.002 and abs(co[0]) < 0.018:
        return THROAT
    return SOOT


def body_color(co, n):
    return kit.mottle(SOOT, co, 0.12, 40)


def wing_color(t, c, top):
    col = nh.lerp(SOOT, SOOT_PALE, 0.5 * nh.smoothstep(0.3, 0.7, t) * nh.smoothstep(0.3, 0.6, c))
    if not top:
        col = nh.lerp(col, SOOT_PALE, 0.4)
    return col


# head + body as one cigar-shaped loft: the broad, flat head is nearly as wide as the body and
# runs into it with no neck; a tiny bill over a wide gape. (y, centre z, half width, up, down)
TRUNK = [
    (-0.172, 0.008, 0.012, 0.010, 0.010),
    (-0.165, 0.010, 0.022, 0.017, 0.018),
    (-0.152, 0.012, 0.031, 0.023, 0.026),
    (-0.135, 0.012, 0.036, 0.027, 0.030),
    (-0.115, 0.008, 0.039, 0.030, 0.034),
    (-0.080, 0.002, 0.042, 0.033, 0.036),
    (-0.020, 0.000, 0.043, 0.034, 0.036),
    (0.040, 0.000, 0.037, 0.030, 0.031),
    (0.090, 0.002, 0.025, 0.020, 0.021),
    (0.120, 0.003, 0.015, 0.012, 0.012),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=24, sub=4)


def trunk_color(co, n):
    if co[1] < -0.12:
        return head_color(co, n)
    return body_color(co, n)


def body(b):
    b.add(trunk(), trunk_color)
    b.add(kit.tail_panel(0.10, 0.085, 0.016, 0.042, fork=0.55, thickness=0.008), SOOT)


def details(mb):
    mb.add(qk.bill((0, -0.168, 0.008), 0.011, 0.008, 0.012, hook=0.6, taper=0.7), (0.04, 0.04, 0.04),
           alpha=nh.HORN_ALPHA)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.2, -0.150, 0.018), 0.0056, SOOT, (0.06, 0.04, 0.03), ring=(0.05, 0.045, 0.04),
                ring_r=1.15)
    ref.free()


WING = dict(
    leading=((0.0, -0.045), (0.4, -0.05), (1.0, 0.10)),
    chord=((0.0, 0.09), (0.35, 0.07), (1.0, 0.008)),
    dihedral=((0.0, 0.0), (0.3, 0.006), (1.0, -0.012)),
    thickness=((0.0, 0.02), (0.3, 0.01), (1.0, 0.003)),
    stations=24,
)


def build():
    return kit.flier(NAME, body, wing_color, 0.42, WING, details, voxel=0.005, max_tris=4000, root_x=0.035)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
