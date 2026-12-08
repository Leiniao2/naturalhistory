"""
Procedural Eophyllium messelensis (middle Eocene Messel pit, Germany, about 47 million years
old; the oldest known leaf insect) for map colonies (Ground style, mapLegs 3).

A leaf insect about 6 cm long: a small head with short antennae, a narrow thorax and a broad,
flat, leaf-shaped abdomen with a midrib and side veins, and short legs with flat, leaf-like
lobes on the femora. Leaf green with a yellowish rim and brown blotches like a damaged leaf.
Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Eophyllium.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

LEAF = (0.32, 0.50, 0.14)
RIM = (0.62, 0.62, 0.24)
VEIN = (0.50, 0.58, 0.22)
BLOTCH = (0.42, 0.30, 0.12)
LEG = (0.36, 0.50, 0.16)
DARK = (0.16, 0.18, 0.06)


def leaf_outline(y0, y1, half_w, n=24):
    """Right half outline of the leaf-shaped abdomen, front to tip."""
    pts = []
    for i in range(n + 1):
        t = i / n
        wdt = half_w * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7 * (1 - 0.3 * t)
        pts.append((wdt, y0 + (y1 - y0) * t))
    return pts


def build():
    B = 0.05
    y0, y1 = -0.593, 0.54
    w = k.Walker(B, y0, y1, LEG, DARK)
    zc = B + 0.03
    parts = [
        (nh.ellipsoid((0, -0.46, zc + 0.01), (0.045, 0.045, 0.030), 3), k.shade(LEAF)),
        (nh.uv_ellipsoid((0, -0.36, zc), (0.040, 0.06, 0.028), 12, 8), k.shade(LEAF)),
        (nh.uv_ellipsoid((0, -0.22, zc), (0.070, 0.09, 0.030), 12, 8), k.shade(LEAF)),
        (nh.tube([(0, -0.14, zc), (0, 0.5, zc)], [0.035, 0.012], sides=8, scale_xy=(1.0, 0.7)), k.shade(LEAF)),
    ]
    k.segs(w.mb, parts, voxel=0.006, max_tris=2500)
    k.eyes(w.mb, 0.04, -0.47, zc + 0.012, 0.014, col=(0.35, 0.28, 0.10))
    # the leaf: a thin cambered sheet, painted with midrib, side veins, rim and blotches
    half = leaf_outline(-0.16, 0.54, 0.26)
    outline = [(x, y, zc + 0.012 - 0.025 * (x / 0.26) ** 2) for x, y in half] + \
              [(-x, y, zc + 0.012 - 0.025 * (x / 0.26) ** 2) for x, y in reversed(half[1:-1])]
    leaf = nh.flat_panel(outline, thickness=0.010)
    # subdivide the sheet so the painted veins read
    bmesh_mod = __import__("bmesh")
    bmesh_mod.ops.subdivide_edges(leaf, edges=leaf.edges[:], cuts=3, use_grid_fill=True)
    for v in leaf.verts:
        v.co.z = zc + 0.012 - 0.025 * (abs(v.co.x) / 0.26) ** 2 + (0.005 if v.co.z > zc + 0.012 - 0.025 * (abs(v.co.x) / 0.26) ** 2 else -0.005)

    def lcol(co, n):
        x, y = abs(co.x), co.y
        t = (y + 0.16) / 0.70
        edge = math.sin(math.pi * min(1.0, max(0.0, t) * 1.05)) ** 0.7 * (1 - 0.3 * t) * 0.26
        c = LEAF
        if x < 0.012:
            c = VEIN
        else:
            phase = (y - x * 0.9) * 26.0
            if abs(math.sin(phase)) > 0.94:
                c = nh.lerp(c, VEIN, 0.7)
        if x > edge - 0.02:
            c = nh.lerp(c, RIM, 0.8)
        m = max(k.gauss(co.x, y, 0.12, 0.12, 0.03, 0.04), k.gauss(co.x, y, -0.08, 0.32, 0.025, 0.03))
        c = nh.lerp(c, BLOTCH, min(1.0, m * 1.2))
        h = max(0.0, n.dot(k.LIGHT)) ** 10
        return nh.lerp(c, (0.9, 0.95, 0.7), h * 0.25)
    w.mb.add(leaf, lcol)
    for s in (-1, 1):
        k.antenna(w.mb, (s * 0.015, -0.50, zc + 0.02), (s * 0.4, -1.0, 0.1), 0.10, 0.005, DARK, curl=0.05, beads=True)
    # legs with leafy femoral lobes
    for pair, hy, kf, ff, kx, fx, ku in ((0, -0.36, 0.75, 0.55, 0.12, 0.17, 0.04), (1, -0.24, 0.10, 0.05, 0.22, 0.30, 0.025),
                                         (2, -0.18, 0.05, 0.15, 0.30, 0.36, 0.012)):
        w.leg(pair, 0.04, hy, kx, kf, ku, fx, ff, r=0.009, tarsus=0.05)
        for s in (-1, 1):
            a = Vector((s * 0.04, hy, B + 0.01))
            b = Vector((s * kx, w.third(pair, kf), w.hip + ku))
            m = a.lerp(b, 0.5)
            d = (b - a).normalized()
            side = Vector((-d.y, d.x, 0)).normalized()
            lobe = [tuple(a + side * 0.0 + Vector((0, 0, 0.006))), tuple(m + side * 0.035 + Vector((0, 0, 0.006))),
                    tuple(b + Vector((0, 0, 0.006))), tuple(m - side * 0.02 + Vector((0, 0, 0.006)))]
            if s < 0:
                lobe = list(reversed(lobe))
            w.mb.add(nh.flat_panel(lobe, thickness=0.006), k.shade(LEAF))
    return w.finish("Eophyllium")


if __name__ == "__main__":
    nh.run(build, "Eophyllium", background=(0.22, 0.20, 0.14), views=((35, 30), (0, 80), (-90, 8)))
