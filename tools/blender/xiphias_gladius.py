"""
Procedural swordfish (Xiphias gladius; open oceans worldwide) for the map.

A big billfish, usually up to about 3 m long, about a third of it the long, flat, sword-like
bill (the upper jaw, flattened top to bottom, unlike the round spear of marlins). Adults have
a round, elongate, scaleless body, a very tall rigid sickle-shaped first dorsal fin set just
behind the head, long sickle pectoral fins low on the flanks, no pelvic fins, a small second
dorsal and anal fin near the tail, one big keel on each side of the tail stalk and a huge
crescent tail; a large eye. Dark purplish to bronze-brown above, fading to a pale
brownish-silver belly; fins dark brown.

Usage:
  blender --background --python tools/blender/xiphias_gladius.py -- [--quality --detail scales] [--render out.png]

Output: Assets/Resources/Models/Species/XiphiasGladius.fbx (Swim: pivot at the body centre,
facing -Y).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_tl_open_kit as kit  # noqa: E402

NAME = "XiphiasGladius"
BACK = (0.085, 0.055, 0.085)
FLANK = (0.32, 0.23, 0.20)
BELLY = (0.66, 0.61, 0.57)
FIN = (0.075, 0.055, 0.065)
BILL_TOP = (0.09, 0.07, 0.07)
BILL_LOW = (0.40, 0.34, 0.30)

AXIS = [(0.56, 0.0, 0.0, 0.0), (0.52, 0.0, 0.018, 0.016), (0.46, 0.0, 0.026, 0.028),
        (0.36, 0.0, 0.045, 0.054), (0.20, 0.0, 0.068, 0.084), (0.00, 0.0, 0.084, 0.104),
        (-0.15, 0.0, 0.088, 0.110), (-0.25, 0.002, 0.078, 0.096), (-0.33, 0.010, 0.055, 0.064),
        (-0.39, 0.015, 0.034, 0.036), (-0.42, 0.016, 0.0, 0.0)]
P = kit.Profile(AXIS)


def paint(co, n):
    s = P.s(co)
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.8, -0.1, s))
    c = nh.lerp(c, BACK, nh.smoothstep(-0.05, 0.6, s))
    if co.y < -0.30:  # the lower jaw and throat stay pale
        c = nh.lerp(c, BELLY, nh.smoothstep(-0.2, -0.7, s) * 0.6)
    return c


def bill_col(co, n):
    return nh.lerp(BILL_LOW, BILL_TOP, nh.smoothstep(-0.4, 0.4, n.z))


def make():
    s = tp.Spec(name=NAME, axis=AXIS, paint=paint, power=2.0, pivot="centre",
                eye=(0.044, -0.335, 0.026, 0.021), eye_col=(0.18, 0.20, 0.24),
                voxel=0.008, max_tris=9000,
                # short pointed lower jaw under the bill base; keels on the tail stalk
                tubes=[([(0, -0.30, -0.030), (0, -0.40, -0.012), (0, -0.47, 0.000)], [0.030, 0.016, 0.004], False)],
                blobs=[((0.022, 0.47, 0.0), (0.030, 0.07, 0.010), True)])

    def crisp(mb, s):
        # the sword: long, flat, tapering, the upper jaw continuing the head
        pts = [(0, -0.39, 0.014), (0, -0.50, 0.010), (0, -0.62, 0.006), (0, -0.74, 0.002), (0, -0.84, -0.002)]
        mb.add(nh.tube(pts, [0.040, 0.033, 0.024, 0.013, 0.0], sides=12, scale_xy=(1.0, 0.27)), bill_col)
        # tall rigid sickle first dorsal fin just behind the head
        z0 = P.top(-0.22) - 0.012
        kit.fin(mb, [(0, -0.29, P.top(-0.29) - 0.012), (0, -0.21, z0), (0, -0.13, P.top(-0.13) - 0.012)],
                [(0, -0.18, z0 + 0.25), (0, -0.165, z0 + 0.12), (0, -0.125, P.top(-0.13) + 0.025)], FIN, thickness=0.014)
        # first anal fin (sickle), small second dorsal and anal near the tail
        zb = P.bot(0.02) + 0.012
        kit.fin(mb, [(0, -0.04, zb), (0, 0.06, P.bot(0.06) + 0.012)],
                [(0, 0.05, zb - 0.12), (0, 0.075, P.bot(0.06) - 0.015)], FIN, thickness=0.012)
        kit.fin(mb, [(0, 0.37, P.top(0.37) - 0.008), (0, 0.41, P.top(0.41) - 0.008)],
                [(0, 0.42, P.top(0.37) + 0.045), (0, 0.43, P.top(0.41) + 0.005)], FIN, thickness=0.008)
        kit.fin(mb, [(0, 0.36, P.bot(0.36) + 0.008), (0, 0.40, P.bot(0.40) + 0.008)],
                [(0, 0.41, P.bot(0.36) - 0.040), (0, 0.42, P.bot(0.40) - 0.005)], FIN, thickness=0.008)
        # huge crescent tail
        kit.crescent_tail(mb, 0.535, 0.0, 0.33, 0.15, 0.075, FIN, thickness=0.014)
        # long sickle pectoral fins low on the flanks (no pelvic fins)
        kit.paired_fin(mb, (0.070, -0.27, -0.055), (0.060, -0.22, -0.070), (0.20, -0.06, -0.16),
                       (0.18, -0.07, -0.165), FIN, thickness=0.010)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    kit.run(make, NAME)
