"""
Procedural Columnaria alveolata (Ordovician colonial rugose coral, North America) for map
colonies (Fixed style).

A massive, cushion-shaped coral head built of hundreds of long, slender corallites packed
so tightly that their walls are shared and polygonal (mostly six-sided), like a honeycomb
seen from above. Each corallite opens in a shallow cup (calice) with fine radiating septa,
where a small polyp lived. Built as a dome of hexagonal prisms, each with a pale wall rim,
a darker sunken calice with radial septa and, in some, an extended polyp. Cream walls,
brown calices. Pivot on the sea floor (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/columnaria_alveolata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ColumnariaAlveolata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "ColumnariaAlveolata"
WALL = (0.86, 0.80, 0.66)
SIDE = (0.62, 0.55, 0.42)
CALICE = (0.42, 0.28, 0.18)
POLYP = (0.82, 0.58, 0.46)

R = 0.62      # colony radius at the base
HT = 0.50     # colony height (cushion / low dome, height ~0.4-0.5 x width in museum heads)
S = 0.028     # hexagon circumradius of one corallite (~ 26 corallites across)
PTS = []


def _cap():
    # spherical cap through (R, 0) and (0, HT), measured by arc length so cells keep their size
    rs = (R * R + HT * HT) / (2 * HT)
    tmax = math.acos((rs - HT) / rs)
    return rs, tmax, rs * tmax


RS, TMAX, ARC = _cap()


def surf(px, py):
    """Planar point (arc-length polar coords) -> point and normal on the dome."""
    rho = math.hypot(px, py)
    a = math.atan2(py, px)
    wob = 1.0 + 0.05 * math.sin(a * 3 + 1) + 0.03 * math.sin(a * 5 + 2)
    t = min(rho / (ARC * wob), 1.0) * TMAX
    lump = 1.0 + 0.035 * noise.noise(Vector((px * 2.5, py * 2.5, 0.3)))
    r = RS * math.sin(t) * wob * lump
    z = (RS * math.cos(t) - (RS - HT)) * lump
    # roll the lower edge slightly under (the heads sit on a narrower base)
    k = nh.smoothstep(0.82, 1.0, t / TMAX)
    r *= 1.0 - 0.06 * k
    p = Vector((r * math.cos(a), r * math.sin(a), max(z, 0.0)))
    n = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t) * 1.0)).normalized()
    return p, n, rho / (ARC * wob)


def build():
    mb = nh.MeshBuilder()
    rnd = kit.seeded(5)
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    corner = {}

    def cv(x, y):
        key = (round(x, 4), round(y, 4))
        if key not in corner:
            # jitter shared corners so the cells are irregular polygons, not a perfect honeycomb
            jx = 0.28 * S * noise.noise(Vector((x * 37.0, y * 37.0, 0.7)))
            jy = 0.28 * S * noise.noise(Vector((x * 37.0, y * 37.0, 5.3)))
            corner[key] = bm.verts.new(surf(x + jx, y + jy)[0])
        return corner[key]

    def face(vs, cols):
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        for l, c in zip(f.loops, cols):
            l[cl] = (c[0], c[1], c[2], 1.0)

    w = S * math.sqrt(3)
    n = int(ARC * 1.1 / w) + 2
    polyps = []
    for q in range(-n, n + 1):
        for r in range(-n, n + 1):
            x = w * (q + r / 2.0) + 0.3 * S * noise.noise(Vector((q * 0.7, r * 0.7, 1.1)))
            y = S * 1.5 * r
            cp, cn, u = surf(x, y)
            if u > 1.0:
                continue
            angs = [math.pi / 6 + i * math.pi / 3 for i in range(6)]
            # corners shared with neighbours (on the unperturbed lattice)
            xc = w * (q + r / 2.0)
            rim = [cv(xc + S * math.cos(a), y + S * math.sin(a)) for a in angs]
            lip = nh.smoothstep(0.85, 1.0, u)
            depth = 0.024 * (1.0 - 0.7 * lip)
            c = bm.verts.new(cp - cn * depth)
            wall = nh.lerp(WALL, SIDE, 0.6 * nh.smoothstep(0.7, 1.0, u))
            cal = nh.lerp(CALICE, SIDE, 0.3 * lip)
            for i in range(6):
                j = (i + 1) % 6
                face([rim[i], rim[j], c], [wall, wall, cal])
            if u < 0.8 and rnd.random() < 0.05:
                polyps.append((cp - cn * depth * 0.6, cn))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, None, smooth=True)
    # base plate closing the underside (sits on the sea floor)
    base = bmesh.new()
    vs = []
    for i in range(48):
        a = i / 48 * math.tau
        p, _, _ = surf(math.cos(a) * ARC * 2, math.sin(a) * ARC * 2)
        vs.append(base.verts.new((p.x * 0.97, p.y * 0.97, 0.004)))
    base.faces.new(list(reversed(vs)))
    mb.add(base, SIDE)
    # a few extended polyps with short tentacle crowns
    for cp, cn in polyps:
        t1 = cp + cn * 0.035
        mb.add(nh.tube([cp, t1], [0.014, 0.012], sides=6), POLYP)
        side = cn.cross(Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))).normalized()
        up = cn.cross(side)
        for i in range(8):
            a = i / 8 * math.tau
            d = side * math.cos(a) + up * math.sin(a)
            b = t1 + d * 0.011
            mb.add(nh.tube([b, b + d * 0.026 + cn * 0.02], [0.004, 0.0], sides=3), POLYP)
    return kit.finish_fixed(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
