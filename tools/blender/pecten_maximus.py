"""
Procedural Pecten maximus (great scallop, north-east Atlantic) for map colonies (Swim).

A big fan-shaped scallop 10-15 cm across: a deeply cupped, cream-and-pink right (lower) valve
and a flat, red-brown left (upper) valve, both with about 16 broad radial ribs that interlock
in a zigzag along the margin, two equal "ears" beside the straight hinge, and the valves agape
showing the frilled orange-brown mantle with its row of tiny bright blue eyes. Scallops swim
by clapping the valves. Swim style: pivot at the body centre, hinge at +Y, gape toward -Y.

Usage:
  blender --background --python tools/blender/pecten_maximus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PectenMaximus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PectenMaximus"
UPPER = (0.62, 0.24, 0.14)
UPPER_RIB = (0.82, 0.44, 0.26)
LOWER = (0.90, 0.80, 0.66)
LOWER_RIB = (0.96, 0.88, 0.76)
PINK = (0.86, 0.56, 0.46)
MANTLE = (0.78, 0.48, 0.24)
EYE = (0.20, 0.45, 0.95)

HINGE = (0.0, 0.40)
OUT = sh.outline_from_pts([(0.0, 0.40), (-0.22, 0.30), (-0.44, 0.08), (-0.50, -0.14), (-0.40, -0.36),
                           (-0.18, -0.48), (0.0, -0.50), (0.18, -0.48), (0.40, -0.36), (0.50, -0.14),
                           (0.44, 0.08), (0.22, 0.30)])
RIBS = 34.0   # ribs per radian of fan angle (about 16 over the fan)


def rib(u, v):
    return sh.radial(u, v, HINGE, RIBS)


def sculpt(u, v, t):
    return 0.03 * nh.smoothstep(0.15, 0.6, t) * rib(u, v)


def warp(u, v):
    d = sh.dist(u, v, HINGE)
    return 0.018 * (rib(u, v) - 0.5) * nh.smoothstep(0.3, 0.8, d)


def growth(p):
    return 0.5 + 0.5 * math.sin(sh.dist(p.x, p.y, HINGE) * 80 + noise.noise(p * 7))


def col_up(p, n):
    c = nh.lerp(UPPER, UPPER_RIB, 0.8 * nh.smoothstep(0.55, 0.95, rib(p.x, p.y)))
    c = nh.lerp(c, (0.40, 0.14, 0.08), 0.25 * nh.smoothstep(0.7, 1.0, growth(p)))
    return nh.lerp(c, PINK, 0.5 * nh.smoothstep(0.15, 0.0, sh.dist(p.x, p.y, HINGE)))


def col_low(p, n):
    c = nh.lerp(LOWER, LOWER_RIB, nh.smoothstep(0.55, 0.95, rib(p.x, p.y)))
    c = nh.lerp(c, PINK, 0.35 * nh.smoothstep(0.25, 0.6, sh.dist(p.x, p.y, HINGE)) * (1 - rib(p.x, p.y)))
    return nh.lerp(c, (0.70, 0.60, 0.48), 0.2 * nh.smoothstep(0.7, 1.0, growth(p)))


def ear(sx, z0, col):
    pts = [(0.0, 0.43, 0), (sx * 0.30, 0.43, 0), (sx * 0.26, 0.28, 0), (sx * 0.10, 0.26, 0)]
    if sx < 0:
        pts = list(reversed(pts))
    bm = nh.flat_panel(pts, thickness=0.025)
    nh.transform(bm, Matrix.Translation((0, 0, z0)))
    return bm, col


def build():
    mb = nh.MeshBuilder()
    gape = math.radians(7)
    sh.clam(mb, Matrix.Identity(4), OUT, 0.035, col_up, infl2=0.17, col2=col_low, peak=(0.0, 0.36),
            power=0.6, sculpt=sculpt, kind="lay", gape=gape, hinge=HINGE, warp=warp, n_r=10, n_a=56)
    for sx in (-1, 1):
        mb.add(*ear(sx, 0.0, (0.80, 0.56, 0.42)))
    # mantle edge with blue eyes, between the gaping valves
    pts, eyes = [], []
    for k in range(25):
        a = math.radians(205 + k * (130 / 24))
        r = OUT(a) * 0.94
        x, y = r * math.cos(a), r * math.sin(a)
        dy = HINGE[1] - y
        z = dy * math.sin(gape) * 0.45
        pts.append(Vector((x, y, z)))
    sh.mantle_edge(mb, pts, 0.02, MANTLE)
    for i, p in enumerate(pts[1:-1]):
        if i % 2 == 0:
            mb.add(nh.ellipsoid(tuple(p + Vector((0, -0.018, 0.012))), (0.011,) * 3, subdivisions=1), EYE)
        else:
            mb.add(nh.tube([p, p + Vector((0, -0.05, 0.0))], [0.006, 0.0], sides=4), MANTLE)
    return sh.finish_swim(mb, NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.SWIM_VIEWS)
