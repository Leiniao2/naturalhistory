"""
Procedural Myalina subquadrata (Late Carboniferous-Permian mussel-like bivalve, shallow muddy and
brackish bays of North America) for map colonies (Fixed).

A clump of thick, pointed, mussel-shaped shells 5-10 cm long: the beak sits right at the sharp
front tip, the straight hinge line runs back to a blunt corner and the hind end is broad and
squarish (subquadrate), so the outline is a fat wedge rather than Mytilus' slender teardrop. The
heavy valves are swollen along a ridge from the beak and slightly twisted along their length.
Olive-brown skin (periostracum) banded by darker growth lines, worn to grey at the beaks. They
stand beak-down in the mud, leaning on one another, tied together and to the bottom by golden
byssus threads. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/myalina_subquadrata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MyalinaSubquadrata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "MyalinaSubquadrata"
DARK = (0.18, 0.13, 0.07)
OLIVE = (0.42, 0.34, 0.16)
TAN = (0.62, 0.50, 0.28)
GREY = (0.62, 0.60, 0.54)
SEAM = (0.08, 0.06, 0.04)
MANTLE = (0.70, 0.52, 0.30)
BYSSUS = (0.72, 0.58, 0.28)
MUD = ((0.44, 0.41, 0.35), (0.54, 0.51, 0.44))

UMBO = (-0.56, 0.15)
# beak at the front tip, straight hinge back to a blunt corner, broad squarish hind end
OUT = sh.outline_from_pts([(-0.64, 0.16), (-0.46, 0.22), (-0.10, 0.28), (0.28, 0.34), (0.46, 0.26),
                           (0.50, 0.00), (0.42, -0.26), (0.16, -0.32), (-0.18, -0.20), (-0.48, 0.04)])


def warp(u, v):
    """The slight twist: the commissure leans one way at the front and the other behind."""
    return 0.10 * (u + 0.5) * v


def sculpt(u, v, t):
    x = sh.dist(u, v, UMBO) * 11 + 0.25 * noise.noise(Vector((u, v, 0)) * 6)
    return 0.008 * (1.0 - (x - math.floor(x))) * nh.smoothstep(0.3, 0.7, t)


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    band = 0.5 + 0.5 * math.sin(d * 17 + noise.noise(p * 3) * 0.6)
    c = nh.lerp(TAN, OLIVE, 0.4 + 0.4 * nh.smoothstep(0.2, 0.9, d))
    c = nh.lerp(c, DARK, 0.6 * nh.smoothstep(0.75, 1.0, band) * nh.smoothstep(0.15, 0.4, d))
    c = nh.lerp(c, GREY, nh.smoothstep(0.24, 0.06, d))
    return nh.lerp(c, SEAM, nh.smoothstep(0.02, 0.008, abs(p.x - warp(p.y, p.z))))


def myalina(mb, m, rnd, gape=0.0):
    sh.clam(mb, m, OUT, 0.15, col, peak=(-0.32, 0.10), power=0.5, sculpt=sculpt, warp=warp,
            gape=gape, hinge=(0.0, 0.26), n_r=9, n_a=28, inner=gape > 0)
    if gape > 0:   # a glimpse of the mantle at the gaping hind end
        pts = [m @ Vector((0.012, 0.20 + 0.20 * math.cos(a), 0.0 + 0.20 * math.sin(a))) for a in
               [math.radians(x) for x in range(-60, 41, 10)]]
        sh.mantle_edge(mb, pts, 0.016, MANTLE)
    sh.byssus(mb, m @ Vector((0, -0.30, -0.08)), rnd, n=4, reach=0.12, spread=0.16, col=BYSSUS)


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(8)
    sh.mud(mb, 1.0, MUD, seed=4)
    # (x, y, z, yaw, tilt, roll, scale, gape): an untidy bed, some lying on a valve, some propped
    # up on their neighbours, beaks mostly toward the middle where the byssus ties them together
    spots = [(0.36, 0.06, 0.07, 120, 12, 82, 0.85, 0), (-0.32, 0.26, 0.07, -150, 10, -85, 0.85, 0),
             (0.14, 0.44, 0.07, 160, 14, 82, 0.8, 0), (-0.30, -0.24, 0.07, -35, 10, 88, 0.8, 0),
             (0.22, -0.34, 0.07, 10, 8, -80, 0.75, 0), (-0.52, 0.02, 0.07, -70, 12, 85, 0.7, 0),
             (0.62, -0.18, 0.06, 75, 5, 90, 0.6, 0),
             (0.02, 0.10, 0.24, 175, 58, 10, 1.0, 4), (0.20, 0.10, 0.20, 100, 40, 40, 0.85, 3),
             (-0.14, 0.04, 0.20, -95, 45, -35, 0.8, 0), (0.0, -0.14, 0.17, 20, 35, 25, 0.75, 0)]
    for x, y, z, yaw, tilt, roll, k, gape in spots:
        # local -Y (beak) tipped down into the mud by `tilt`, +Y (hind end) pointing outward
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y") @
             Matrix.Scale(k * 0.62, 4))
        myalina(mb, m, rnd, math.radians(gape))
    return sh.finish_fixed(mb, NAME, roughness=0.4)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
