"""
Procedural Ctenoides ales (disco clam, electric flame scallop; Indo-Pacific coral reefs) for map
colonies (Swim).

A small file clam 5-8 cm across: two thin, oblique-oval, finely ribbed cream-and-tan valves,
agape along the whole margin except the hinge, the gape filled with the bright red mantle and
fringed all round with a mop of long, slender red tentacles; along each mantle edge runs a thin
bright white, silvery strip (the light-reflecting silica tissue that makes it "flash" like a
disco light). It swims by clapping its valves. Swim style: pivot at the body centre, hinge at +Y,
gape toward -Y.

Usage:
  blender --background --python tools/blender/ctenoides_ales.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CtenoidesAles.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "CtenoidesAles"
CREAM = (0.86, 0.80, 0.68)
TAN = (0.62, 0.46, 0.32)
RED = (0.80, 0.07, 0.05)
DEEP_RED = (0.52, 0.03, 0.04)
TENT = (0.92, 0.16, 0.10)
SILVER = (0.96, 0.97, 1.0)

HINGE = (0.0, 0.46)
OUT = sh.outline_from_pts([(0.0, 0.47), (-0.22, 0.42), (-0.38, 0.18), (-0.42, -0.14), (-0.30, -0.42),
                           (-0.06, -0.54), (0.18, -0.50), (0.34, -0.28), (0.38, 0.04), (0.28, 0.34)])
GAPE = math.radians(22)
ARC = (165, 375)      # the gaping margin (degrees round the outline), all but the hinge


def sculpt(u, v, t):
    return 0.006 * sh.radial(u, v, HINGE, 40) * nh.smoothstep(0.2, 0.6, t)


def col(p, n):
    rib = sh.radial(p.x, p.y, HINGE, 40)
    d = sh.dist(p.x, p.y, HINGE)
    c = nh.lerp(CREAM, TAN, 0.35 * nh.smoothstep(0.5, 1.0, rib) + 0.25 * nh.smoothstep(0.4, 0.9, d))
    c = nh.lerp(c, TAN, 0.3 * nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.sin(d * 60 + noise.noise(p * 6))))
    return c


def opened(p):
    """Local point p on the closed upper valve -> where it is once the valve gapes."""
    r = (Matrix.Translation((0, HINGE[1], 0)) @ Matrix.Rotation(-GAPE, 4, "X") @
         Matrix.Translation((0, -HINGE[1], 0)))
    return r @ Vector(p)


def lip(a, upper, k=0.93):
    R = OUT(a) * k
    p = Vector((R * math.cos(a), R * math.sin(a), 0.012 if upper else -0.012))
    return opened(p) if upper else p


def curtain(mb, n=36):
    """The red mantle filling the gape: a strip from lower lip to upper lip, sagging inward."""
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        a = math.radians(ARC[0] + (ARC[1] - ARC[0]) * i / n)
        lo, hi = lip(a, False, 0.90), lip(a, True, 0.90)
        mid = lo.lerp(hi, 0.5)
        inward = Vector((-math.cos(a), -math.sin(a), 0)) * 0.11
        rows.append([bm.verts.new(lo), bm.verts.new(mid + inward), bm.verts.new(hi)])
    for i in range(n):
        for j in range(2):
            bm.faces.new([rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    # point the faces outward (away from the body centre)
    c = Vector((0, 0, 0.12))
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - c) < 0:
            f.normal_flip()
    mb.add(bm, lambda co, nn: nh.lerp(DEEP_RED, RED, 0.35 + 0.35 * noise.noise(co * 14)))


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(3)
    sh.clam(mb, Matrix.Identity(4), OUT, 0.11, col, infl2=0.11, peak=(-0.02, 0.18), power=0.6,
            sculpt=sculpt, kind="lay", gape=GAPE, hinge=HINGE, n_r=9, n_a=40)
    curtain(mb)
    for upper in (True, False):
        out_z = 1.0 if upper else -1.0
        # red mantle lip with the bright silver strip along it
        pts = [lip(math.radians(ARC[0] + (ARC[1] - ARC[0]) * i / 30), upper) for i in range(31)]
        sh.mantle_edge(mb, pts, 0.018, RED)
        stripe = [p + Vector((0, 0, -0.012 * out_z)) for p in
                  (lip(math.radians(ARC[0] + (ARC[1] - ARC[0]) * i / 30), upper, 0.965) for i in range(31))]
        mb.add(nh.tube(stripe, [0.011] * len(stripe), sides=5), SILVER)
        # the mop of long red tentacles
        for i in range(64):
            a = math.radians(ARC[0] + 6 + (ARC[1] - ARC[0] - 12) * (i + rnd.uniform(-0.4, 0.4)) / 63)
            b = lip(a, upper, rnd.uniform(0.86, 0.93))
            radial = Vector((math.cos(a), math.sin(a), 0))
            if upper:
                radial = (opened(b + radial) - b).normalized()
            L = rnd.uniform(0.12, 0.30)
            d = (radial + Vector((0, 0, rnd.uniform(-0.1, 0.5) * out_z))).normalized()
            bend = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * 0.5
            pts, p, dd = [b], b.copy(), d.copy()
            for q in range(4):
                p = p + dd * L / 4
                pts.append(p.copy())
                dd = (dd + bend * (0.4 + 0.3 * q)).normalized()
            mb.add(nh.tube(pts, [0.008, 0.007, 0.0055, 0.004, 0.0], sides=4), TENT)
    return sh.finish_swim(mb, NAME, roughness=0.4)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.SWIM_VIEWS)
