"""
Procedural Juracimbrophlebia ginkgofolia, a Middle Jurassic hangingfly, in flight,
for map swarms.

A slender scorpionfly relative from the 165-million-year-old Daohugou beds of Inner
Mongolia, China, with a long beak-like head and chewing jaws at its tip, like its
living kin, but a pair of broad, multi-lobed, fan-shaped wings that when spread
closely matched the shape, size and even the vein pattern of a co-occurring fossil
ginkgo leaf, Yimaia capituliformis - one of the oldest known cases of an insect
mimicking a plant, long before flowering plants existed. Its long, down-curved
proboscis was probably used to drink pollination drops from the ginkgo's seed
cones, a gymnosperm's answer to nectar. Yellow-green and leaf-brown in colour.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/juracimbrophlebia_ginkgofolia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GinkgoMimicHangingfly.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

LEAF = (0.62, 0.58, 0.20)         # yellow-green, like a ginkgo leaf
LEAF_EDGE = (0.46, 0.34, 0.12)    # autumn-brown toward the margin
BODY = (0.34, 0.26, 0.12)
HEAD = (0.42, 0.32, 0.14)
LEG = (0.40, 0.31, 0.15)
VEIN = (0.30, 0.24, 0.10)


def ginkgo_chord(width, offset=0.32, root=0.30, lobes=3, lobe_depth=0.10):
    """A broad, fan-shaped, multi-lobed wing outline (a ginkgo leaf's fan blade): wide and
    rounded, narrowed to shallow notches between `lobes` rounded lobes along the outer margin."""
    def chord(u):
        w = width * (root + (1 - root) * nh.smoothstep(0.0, 0.5, u))
        if u > 0.55:
            t = (u - 0.55) / 0.45
            notch = lobe_depth * (0.5 - 0.5 * math.cos(lobes * math.pi * t))
            w *= (1.0 - 0.30 * t * t) * (1.0 - notch)
        w = max(w, width * 0.03)
        return -w * offset, w * (1 - offset)
    return chord


def wing_col(u, v):
    return nh.lerp(LEAF, LEAF_EDGE, nh.smoothstep(0.55, 0.95, u) * (0.4 + 0.6 * abs(v - 0.5) * 2))


def body_col(co, n):
    c = BODY
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (0.8, 0.78, 0.6), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.3)


def build():
    mb = nh.MeshBuilder()
    mb.add(ik.body([(0, -0.17, 0.015, 0.0, 0.0), (0, -0.16, 0.015, 0.024, 0.028), (0, -0.09, 0.012, 0.034, 0.038),
                    (0, -0.01, 0.006, 0.030, 0.032), (0, 0.09, 0.0, 0.024, 0.024), (0, 0.17, 0.004, 0.016, 0.016),
                    (0, 0.22, 0.012, 0.0, 0.0)], sides=14), body_col)
    # head drawn down into a long beak, as in other scorpionflies/hangingflies
    mb.add(nh.uv_ellipsoid((0, -0.185, 0.016), (0.026, 0.022, 0.026), 12, 8), ik.shade(HEAD, 0.3))
    beak = [Vector((0, -0.20, -0.004)), Vector((0, -0.225, -0.045)), Vector((0, -0.245, -0.09)),
            Vector((0, -0.25, -0.125))]
    mb.add(kit.limb(beak, [0.016, 0.012, 0.009, 0.006], sides=9), ik.shade((0.56, 0.42, 0.18), 0.3))
    for s in (-1, 1):
        mb.add(kit.cone((s * 0.004, -0.25, -0.123), (-s * 0.003, -0.258, -0.14), 0.004, sides=5), (0.1, 0.08, 0.05))
        ik.compound_eye(mb, (s * 0.026, -0.188, 0.022), (0.015, 0.016, 0.018), (0.08, 0.06, 0.04))
        ik.antenna(mb, [(s * 0.008, -0.20, 0.038), (s * 0.04, -0.27, 0.085), (s * 0.08, -0.36, 0.11)],
                   0.0035, 0.002, (0.2, 0.17, 0.08), segs=15)
        for y, d, L in ((-0.11, -0.015, 0.75), (-0.055, 0.02, 0.85), (0.0, 0.055, 0.95)):
            h = Vector((s * 0.018, y, -0.018))
            k = h + Vector((s * 0.035, d * L, -0.045 * L))
            a = k + Vector((s * 0.009, 0.06 * L, -0.055 * L))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.038 * L, -0.012))], [0.0048, 0.0040, 0.0032, 0.0018], LEG, tarsi=4,
                   claw=True)
    for hinge_y, sweep, lift in ((-0.075, -2, 8), (-0.01, 14, 6)):
        ik.place_wing(mb, lambda: ik.wing(0.30, ginkgo_chord(0.235, offset=0.30, root=0.32, lobes=3, lobe_depth=0.16),
                                          wing_col, nu=30, nv=9, thickness=0.004, clear=True, vein_col=VEIN,
                                          vein_w=0.0018, venation=dict(n_long=9, forks=0.6, cross=0.10,
                                          open_cells=2.4, wobble=0.012, samples=34), seed=58),
                      hinge=(0.018, hinge_y, 0.030), sweep=sweep, lift=lift)
    return ik.flier_finish(mb, "GinkgoMimicHangingfly", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "GinkgoMimicHangingfly", **ik.FLIER_VIEWS)
