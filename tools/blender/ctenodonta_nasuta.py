"""
Procedural Ctenodonta nasuta (a Middle-Late Ordovician nut clam of North America; the oldest
known bivalve with siphons) for map colonies (Fixed).

Small, smooth clams 2-3 cm long, rounded and swollen in front and drawn out behind into a
blunt "nose", pale ochre-brown with fine growth lines. They lived buried in the soft lime mud,
the hind end up and short siphons drawing water down to the gills; one lies washed out on its
side. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/ctenodonta_nasuta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CtenodontaNasuta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "CtenodontaNasuta"
OCHRE = (0.72, 0.56, 0.34)
BROWN = (0.46, 0.32, 0.18)
PALE = (0.86, 0.78, 0.62)
SIPHON = (0.84, 0.70, 0.56)

UMBO = (-0.12, 0.26)
# rounded front, posterior drawn out into a blunt rostrum ("nasuta")
OUT = sh.outline_from_pts([(-0.42, 0.16), (-0.24, 0.27), (0.0, 0.26), (0.30, 0.16), (0.54, 0.06), (0.56, -0.04),
                           (0.36, -0.12), (0.02, -0.24), (-0.30, -0.20), (-0.46, -0.04)])


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 60 + noise.noise(p * 6))
    c = nh.lerp(OCHRE, BROWN, 0.55 * nh.smoothstep(0.6, 1.0, g) + 0.2 * nh.smoothstep(0.3, 0.6, d))
    c = nh.lerp(c, PALE, 0.7 * nh.smoothstep(0.12, 0.03, d))
    return nh.lerp(c, BROWN, nh.smoothstep(0.02, 0.008, abs(p.x)))


def clam(mb, m, siphon=True):
    sh.clam(mb, m, OUT, 0.15, col, peak=(-0.15, 0.10), power=0.55, n_r=12, n_a=30, inner=False)
    if siphon:
        s = m.to_scale().x
        sh.siphons(mb, m @ Vector((0, 0.52, 0.02)), (m.to_3x3() @ Vector((0, 1, 0.1))).normalized(), 0.14 * s,
                   0.032 * s, SIPHON, fringe=False, sides=8)


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 0.9, ((0.40, 0.38, 0.34), (0.50, 0.47, 0.41)))
    for x, y, yaw, k in ((-0.28, -0.05, 30, 0.85), (0.22, 0.25, -40, 0.8), (0.30, -0.30, 100, 0.7)):
        m = (Matrix.Translation((x, y, -0.10)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(55), 4, "X") @ Matrix.Scale(k, 4))
        clam(mb, m)
    m = (Matrix.Translation((-0.15, -0.42, 0.07)) @ Matrix.Rotation(math.radians(-35), 4, "Z") @
         Matrix.Rotation(math.radians(-78), 4, "Y") @ Matrix.Scale(0.7, 4))
    clam(mb, m, siphon=False)
    return sh.finish_buried(mb, NAME, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
