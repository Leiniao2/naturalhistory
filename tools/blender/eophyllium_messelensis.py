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


def leaf_outline(y0, y1, half_w, n=40, notches=6):
    """Right half outline of the leaf-shaped abdomen, front to tip, with the shallow notches at
    the segment margins that living leaf insects show."""
    pts = []
    for i in range(n + 1):
        t = i / n
        wdt = edge_w(y0 + (y1 - y0) * t, y0, y1, half_w)
        ph = (t * notches) % 1.0
        wdt *= 1.0 - 0.07 * max(0.0, 1.0 - ph / 0.25) * (0.3 < t < 0.95)
        pts.append((wdt, y0 + (y1 - y0) * t))
    return pts


def edge_w(y, y0, y1, half_w):
    t = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
    # broad oval, widest a little behind the middle, with a short blunt tip
    u = 0.10 + 0.90 * t
    return half_w * max(0.0, math.sin(math.pi * u)) ** 0.55 * (1.0 - 0.15 * (t - 0.55) ** 2) + 0.012 * (t < 0.999)


def sheet(outline_half, zc, lift, thick, cuts, half_w, y0, y1):
    """A lens-section sheet: thick along the midline, thin at the rim, cambered down at the sides."""
    outline = [(x, y, zc) for x, y in outline_half] + [(-x, y, zc) for x, y in reversed(outline_half[1:-1])]
    bm = nh.flat_panel(outline, thickness=0.004)
    bmesh_mod = __import__("bmesh")
    bmesh_mod.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        w = max(1e-3, edge_w(v.co.y, y0, y1, half_w))
        r = min(1.0, abs(v.co.x) / w)
        top = v.co.z > zc
        camber = -lift * r * r
        v.co.z = zc + camber + (thick * (1 - r * r) ** 0.6 + 0.002 if top else -0.002 - 0.3 * thick * (1 - r * r))
    return bm


def lobe(mb, a, b, s, w_out, w_in, col, z=0.004):
    """A flat leafy lobe along a leg segment a-b (outer edge wider)."""
    m = a.lerp(b, 0.45)
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0)).normalized() * (-s if d.y < 0 else s)
    side = side if side.x * s > 0 else -side
    pts = [a, a.lerp(b, 0.2) + side * w_out * 0.8, m + side * w_out, a.lerp(b, 0.8) + side * w_out * 0.6, b,
           a.lerp(b, 0.7) - side * w_in, m - side * w_in, a.lerp(b, 0.2) - side * w_in * 0.6]
    pts = [tuple(p + Vector((0, 0, z))) for p in pts]
    if s < 0:
        pts = list(reversed(pts))
    mb.add(nh.flat_panel(pts, thickness=0.005), col)


def build():
    B = 0.03
    y0, y1 = -0.593, 0.54
    w = k.Walker(B, y0, y1, LEG, DARK)
    zc = B + 0.022
    # flat head, short prothorax and the broad, flat, triangular mesothorax: one continuous low body
    parts = [
        (nh.uv_ellipsoid((0, -0.45, zc + 0.004), (0.042, 0.05, 0.022), 16, 10), k.shade(LEAF)),
        (nh.uv_ellipsoid((0, -0.375, zc), (0.036, 0.045, 0.018), 14, 8), k.shade(LEAF)),
        (nh.uv_ellipsoid((0, -0.25, zc), (0.085, 0.10, 0.02), 20, 10,
                         deform=lambda v: 1.0 + 0.25 * max(0.0, v.y) * abs(v.x) - 0.2 * max(0.0, -v.y) * abs(v.x)), k.shade(LEAF)),
        (nh.tube([(0, -0.17, zc), (0, 0.48, zc - 0.004)], [0.022, 0.008], sides=10, scale_xy=(1.0, 0.45)), k.shade(LEAF)),
    ]
    k.segs(w.mb, parts, voxel=0.005, max_tris=3000)
    k.eyes(w.mb, 0.038, -0.465, zc + 0.012, 0.012, col=(0.40, 0.33, 0.14))
    # the leaf-shaped abdomen: lens section, notched segment margins, painted midrib and side veins
    AY0, AY1, AW = -0.17, 0.54, 0.25
    leaf = sheet(leaf_outline(AY0, AY1, AW), zc + 0.004, 0.02, 0.010, 4, AW, AY0, AY1)

    def lcol(co, n):
        x, y = abs(co.x), co.y
        edge = edge_w(y, AY0, AY1, AW)
        c = LEAF
        if x < 0.010:
            c = VEIN
        else:
            phase = (y - x * 0.9) * 26.0
            if abs(math.sin(phase)) > 0.95:
                c = nh.lerp(c, VEIN, 0.6)
        if x > edge - 0.018:
            c = nh.lerp(c, RIM, 0.7)
        m = max(k.gauss(co.x, y, 0.12, 0.14, 0.025, 0.03), k.gauss(co.x, y, -0.09, 0.34, 0.02, 0.025))
        c = nh.lerp(c, BLOTCH, min(1.0, m * 1.2))
        h = max(0.0, n.dot(k.LIGHT)) ** 10
        return nh.lerp(c, (0.9, 0.95, 0.7), h * 0.25)
    w.mb.add(leaf, lcol)
    # short leathery tegmina lying flat over the mesothorax and the front of the abdomen
    for s in (-1, 1):
        half = [(0.0, -0.20), (0.05, -0.18), (0.09, -0.12), (0.105, -0.04), (0.09, 0.04), (0.05, 0.09), (0.0, 0.10)]
        pts = [(s * x, y, zc + 0.02 - 0.012 * (x / 0.105) ** 2) for x, y in half]
        if s < 0:
            pts = list(reversed(pts))
        teg = nh.flat_panel(pts, thickness=0.004)

        def tcol(co, n, s=s):
            x, y = abs(co.x), co.y
            c = nh.lerp(LEAF, RIM, 0.15)
            if abs(x - 0.03 - (y + 0.2) * 0.12) < 0.004:
                c = VEIN
            elif abs(math.sin((y + x * 0.6) * 40.0)) > 0.96:
                c = nh.lerp(c, VEIN, 0.6)
            return c
        w.mb.add(teg, tcol)
    for s in (-1, 1):
        k.antenna(w.mb, (s * 0.015, -0.49, zc + 0.012), (s * 0.35, -1.0, 0.05), 0.08, 0.004, LEG, curl=0.03, beads=False)
    # legs: front legs slender and held forward (Eophyllium lacks the fore-leg lobes), mid and
    # hind femora with broad leafy lobes, tibiae with small ones
    LOBE = k.shade(nh.lerp(LEAF, RIM, 0.1))
    # (hy, knee y, foot y, knee x, foot x, knee lift): explicit knee positions so the femora stay
    # short; only the feet have to sit in their leg-pair third for the map gait
    for pair, hy, ky, fy, kx, fx, ku in ((0, -0.385, -0.47, -0.55, 0.075, 0.085, 0.02),
                                         (1, -0.27, -0.20, -0.12, 0.21, 0.29, 0.03),
                                         (2, -0.17, -0.02, 0.20, 0.25, 0.32, 0.03)):
        for s in (-1, 1):
            a = Vector((s * 0.035, hy, B + 0.01))
            kn = Vector((s * kx, ky, w.hip + ku))
            ft = Vector((s * fx, fy, 0.006))
            r = 0.008
            w.mb.add(nh.tube([a, a.lerp(kn, 0.5) + Vector((0, 0, 0.01)), kn], [r * 1.25, r * 1.35, r], sides=6),
                     k.shade(LEG, 0.3))
            w.mb.add(nh.ellipsoid(tuple(kn), (r * 1.05,) * 3, 1), DARK)
            w.mb.add(nh.tube([kn, ft], [r * 0.85, r * 0.6], sides=5), k.shade(LEG, 0.3))
            d = Vector((ft.x - kn.x, ft.y - kn.y, 0)).normalized()
            toe = ft + d * 0.025
            toe.z = 0.0
            w.mb.add(nh.tube([ft, toe], [r * 0.5, r * 0.25], sides=4), DARK)
            if pair == 0:
                lobe(w.mb, kn, ft, s, 0.008, 0.004, LOBE)
            else:
                lobe(w.mb, a.lerp(kn, 0.15), kn, s, 0.045 if pair == 1 else 0.042, 0.02, LOBE)
                lobe(w.mb, kn, ft, s, 0.02, 0.009, LOBE)
    return w.finish("Eophyllium")


if __name__ == "__main__":
    nh.run(build, "Eophyllium", background=(0.22, 0.20, 0.14), views=((35, 30), (0, 80), (-90, 8)))
