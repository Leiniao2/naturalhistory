"""
Procedural Kalligramma haeckeli (Late Jurassic kalligrammatid lacewing, Solnhofen) for map colonies.

One of the "butterflies of the Jurassic": a giant lacewing with a wingspan of up to about
25 cm, its four broad wings dense with fine veins and each marked with a large, dark
eyespot ringed in pale, much like the eyespots of modern butterflies (which evolved them
some 100 million years later). Relatives had long tubular mouthparts for feeding on
fluids from seed plants. Here with wings spread flat: smoky-brown, see-through membranes
(nh_model.WING_ALPHA) under a dense, irregular lacewing net of fine dark veins (nh_venation
"net", each wing its own), and on each wing an opaque black eyespot in a cream ring; a dark
slender body. Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/kalligramma_haeckeli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Kalligramma.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_venation  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (vein_ribbon)
from mathutils import Vector  # noqa: E402

WING = (0.50, 0.38, 0.24)        # smoky brown, see-through (nh_model.WING_ALPHA)
WING_OUTER = (0.36, 0.26, 0.16)
VEIN = (0.20, 0.14, 0.09)
VEIN_FINE = (0.30, 0.23, 0.16)
RING = (0.92, 0.86, 0.66)
SPOT = (0.06, 0.05, 0.05)
BODY = (0.16, 0.12, 0.10)


def wing(mb, outline, sx, z, spot, seed):
    """One wing: outline [(x, y)] for the right side, root to the tip along the leading edge and
    back along the trailing edge; spot (x, y) the eyespot's centre."""
    def at_z(x):
        return z + abs(x) * 0.05

    pts = [(sx * x, y, at_z(x)) for x, y in outline]
    if sx < 0:
        pts = list(reversed(pts))
    bm = nh.flat_panel(pts, thickness=0.006)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mb.add(bm, lambda co, n: nh.lerp(WING, WING_OUTER, nh.smoothstep(0.4, 0.6, abs(co.x))), smooth=False,
           alpha=nh.WING_ALPHA)
    # the eyespot: opaque discs through the membrane, a cream ring round a black centre
    for r, t, col in ((0.060, 0.009, RING), (0.045, 0.011, SPOT)):
        disc = [(sx * (spot[0] + r * math.cos(a)), spot[1] + r * math.sin(a), at_z(spot[0] + r * math.cos(a)))
                for a in (2 * math.pi * k / 20 for k in range(20))]
        mb.add(nh.flat_panel(disc, thickness=t), col, smooth=False)
    # the veins
    tip = max(range(len(outline)), key=lambda i: outline[i][0])
    lead, trail = outline[:tip + 1], outline[tip:][::-1]

    def at(edge, x):
        for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
            if x <= x1:
                t = 0.0 if x1 - x0 < 1e-9 else max(0.0, min(1.0, (x - x0) / (x1 - x0)))
                return y0 + (y1 - y0) * t
        return edge[-1][1]

    def flat(u, v):
        x = lead[0][0] + u * (lead[-1][0] - lead[0][0]) * 0.985
        f, b = at(lead, x), at(trail, x)
        return (x, f + (b - f) * v)

    def pos(u, v):
        x, y = flat(u, v)
        return Vector((sx * x, y, at_z(x)))
    for line, w in nh_venation.veins(flat, seed=seed, **dict(nh_venation.PRESETS["net"], cross=0.058), max_cross=400):
        if len(line) > 6:  # long veins: every 6th sample is smooth enough, and keeps the swarm light
            line = line[:-1:6] + line[-1:]
        hw = 0.0022 * (0.35 + 0.65 * min(1.0, w))
        mb.add(bee.vein_ribbon([pos(u, v) for u, v in line], hw, hw * 0.8, 0.013, normal=(-sx * 0.05, 0, 1)),
               nh.lerp(VEIN_FINE, VEIN, min(1.0, w)), smooth=False)


FORE = [(0.03, -0.1), (0.2, -0.16), (0.42, -0.15), (0.6, -0.08), (0.62, 0.0), (0.5, 0.06), (0.3, 0.06), (0.1, 0.0), (0.03, -0.04)]
HIND = [(0.03, -0.02), (0.15, 0.0), (0.35, 0.03), (0.52, 0.1), (0.52, 0.2), (0.38, 0.26), (0.2, 0.22), (0.07, 0.12), (0.03, 0.04)]


def build():
    mb = nh.MeshBuilder()
    for sx in (1, -1):
        wing(mb, FORE, sx, 0.0, (0.4, -0.05), 3 + sx)
        wing(mb, HIND, sx, -0.006, (0.33, 0.13), 7 + sx)
    rows = [(0, 0.42, 0.0, 0, 0), (0, 0.3, 0.0, 0.025, 0.025), (0, 0.05, 0.0, 0.035, 0.035), (0, -0.08, 0.0, 0.045, 0.04),
            (0, -0.15, 0.0, 0.03, 0.03), (0, -0.2, 0.0, 0.035, 0.03), (0, -0.23, 0.0, 0, 0)]
    mb.add(kit.Spine(rows).mesh(sides=10), BODY)
    kit.eyes(mb, (0.03, -0.2, 0.005), 0.014, iris=(0.25, 0.25, 0.18), pupil=(0.05, 0.05, 0.04))
    for sx in (1, -1):
        mb.add(nh.tube([(sx * 0.01, -0.22, 0.01), (sx * 0.06, -0.38, 0.03), (sx * 0.1, -0.45, 0.03)], [0.003, 0.002, 0.001], sides=4), BODY)
        for y in (-0.12, -0.08, -0.04):
            mb.add(nh.tube([(sx * 0.03, y, -0.02), (sx * 0.1, y - 0.02, -0.06), (sx * 0.12, y, -0.1)], [0.004, 0.003, 0.002], sides=4), BODY)
    return kit.finish(mb, "Kalligramma", pivot="center", roughness=0.6)


if __name__ == "__main__":
    nh.run(build, "Kalligramma", background=(0.45, 0.58, 0.70), views=((35, 30), (0, 89), (-90, 5)))
