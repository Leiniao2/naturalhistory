"""
Procedural Myalina subquadrata (Late Carboniferous-Permian mussel-like bivalve, shallow muddy and
brackish bays of North America) for map colonies (Fixed).

A bed of thick, massive shells 6-10 cm tall (Newell 1942: height 63-97 mm, length 53-78 mm):
boot-shaped, nearly square valves with a pointed beak at the front end of a long straight hinge,
a short posterior "ear" above a shallow sinus and a broadly rounded lower margin, the left valve
more swollen than the right, coarse concentric growth lamellae.
Olive-brown skin (periostracum) banded by darker growth lines, worn to grey at the beaks. Most lie
on their right valve, some propped on neighbours, tied together by golden byssus threads. Pivot on the sea floor, facing -Y.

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

# Newell 1942 (Orthomyalina, pl. 9 figs 1-4): quadrate, nearly acline, boot-shaped valves taller
# than long (height 84 mm, length 64 mm on average): the pointed beak at the front of a long
# straight hinge, a short posterior auricle with a shallow, broad sinus below it, a broadly
# rounded ventral margin, the anteroventral margin a little produced; no anterior lobe.
# u = length (front -u), v = height (hinge +v).
UMBO = (-0.34, 0.53)
OUT = sh.outline_from_pts([(0.37, -0.12), (0.31, 0.14), (0.30, 0.33), (0.35, 0.48), (0.10, 0.49),
                           (-0.20, 0.51), (-0.34, 0.54), (-0.33, 0.36), (-0.35, 0.05), (-0.37, -0.25),
                           (-0.25, -0.46), (0.02, -0.52), (0.27, -0.42)])


def warp(u, v):
    """No twist (Orthomyalina is nearly flat-commissured); a slight inequivalve offset only."""
    return 0.0


def sculpt(u, v, t):
    """Coarse concentric growth lamellae about the beak (the shell is massive, up to ~12 mm)."""
    x = sh.dist(u, v, UMBO) * 15 + 0.25 * noise.noise(Vector((u, v, 0)) * 6)
    return 0.010 * (1.0 - (x - math.floor(x))) * nh.smoothstep(0.3, 0.7, t)


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    band = 0.5 + 0.5 * math.sin(d * 30 + noise.noise(p * 3) * 0.6)
    c = nh.lerp(TAN, OLIVE, 0.4 + 0.4 * nh.smoothstep(0.2, 0.9, d))
    c = nh.lerp(c, DARK, 0.35 * nh.smoothstep(0.8, 1.0, band) * nh.smoothstep(0.15, 0.4, d))
    c = nh.lerp(c, GREY, nh.smoothstep(0.24, 0.06, d))
    return nh.lerp(c, SEAM, nh.smoothstep(0.02, 0.008, abs(p.x - warp(p.y, p.z))))


def myalina(mb, m, rnd, gape=0.0):
    # left valve more convex than the right one it rests on (Newell 1942: pleurothetic, inequivalve)
    sh.clam(mb, m, OUT, 0.15, col, infl2=0.11, peak=(-0.18, 0.22), power=0.5, sculpt=sculpt, warp=warp,
            gape=gape, hinge=(0.0, 0.49), n_r=7, n_a=32, inner=gape > 0)
    if gape > 0:   # a glimpse of the mantle along the gaping ventral margin
        pts = [m @ Vector((0.012, 0.31 * math.cos(a), 0.46 * math.sin(a))) for a in
               [math.radians(x) for x in range(-150, -29, 10)]]
        sh.mantle_edge(mb, pts, 0.016, MANTLE)
    # byssus from the anterior gape below the beak
    sh.byssus(mb, m @ Vector((0, -0.36, 0.22)), rnd, n=4, reach=0.12, spread=0.16, col=BYSSUS)


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(8)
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
