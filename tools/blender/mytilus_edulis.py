"""
Procedural Mytilus edulis (blue mussel, North Atlantic coasts) for map colonies (Fixed).

A clump of wedge-shaped mussels, 5-10 cm long, pointed at the beak end and broadly rounded
behind, glossy blue-black with violet-brown growth bands and worn pale violet beaks, tied to a
rock and to each other by golden byssus threads, the shells slightly agape at the rounded end
showing the brown fringed mantle. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/mytilus_edulis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MytilusEdulis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "MytilusEdulis"
BLACK = (0.06, 0.07, 0.12)
BLUE = (0.16, 0.20, 0.36)
VIOLET = (0.44, 0.34, 0.50)
MANTLE = (0.62, 0.42, 0.22)
BYSSUS = (0.70, 0.56, 0.26)

OUT = sh.outline_from_pts([(-0.58, -0.04), (-0.40, -0.13), (-0.05, -0.19), (0.32, -0.19), (0.52, -0.06),
                           (0.50, 0.12), (0.26, 0.26), (-0.10, 0.20), (-0.46, 0.08)])
UMBO = (-0.52, 0.0)


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    band = 0.5 + 0.5 * math.sin(d * 30 + noise.noise(p * 6) * 2.0)
    c = nh.lerp(BLACK, BLUE, 0.35 + 0.25 * nh.smoothstep(0.3, 1.0, band))
    c = nh.lerp(c, VIOLET, 0.7 * nh.smoothstep(0.22, 0.04, d))
    c = nh.lerp(c, BLACK, nh.smoothstep(0.02, 0.008, abs(p.x)))
    return c


def mussel(mb, m, rnd):
    sh.clam(mb, m, OUT, 0.11, col, peak=(-0.3, 0.02), power=0.55, gape=math.radians(4), hinge=(0.0, 0.18))
    # mantle fringe at the rounded posterior gape
    pts = [m @ Vector((0.0, 0.25 + 0.2 * math.cos(a), 0.02 + 0.17 * math.sin(a))) for a in
           [math.radians(x) for x in range(-50, 51, 10)]]
    sh.mantle_edge(mb, pts, 0.018, MANTLE)
    sh.byssus(mb, m @ Vector((0, -0.25, -0.12)), rnd, n=5, reach=0.15, spread=0.18, col=BYSSUS)


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(4)
    sh.mud(mb, 1.0, ((0.30, 0.28, 0.24), (0.42, 0.38, 0.32)))
    sh.rock(mb, (0.05, 0.1, 0.0), (0.55, 0.45, 0.22), (0.46, 0.44, 0.40), (0.32, 0.30, 0.28), seed=2)
    spots = [(-0.05, -0.15, 0.30, 15, 30, 1.0), (0.35, 0.10, 0.26, -40, 20, 0.9), (-0.40, 0.18, 0.24, 60, 35, 0.85),
             (0.10, 0.42, 0.24, 160, 25, 0.8), (-0.45, -0.35, 0.10, -20, 40, 0.75), (0.48, -0.32, 0.10, 30, 45, 0.7),
             (-0.12, 0.30, 0.38, 110, 55, 0.7)]
    for x, y, z, yaw, pitch, k in spots:
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(pitch), 4, "X") @ Matrix.Rotation(math.radians(80), 4, "Y") @
             Matrix.Scale(k * 0.6, 4))
        mussel(mb, m, rnd)
    return sh.finish_fixed(mb, NAME, roughness=0.35)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
