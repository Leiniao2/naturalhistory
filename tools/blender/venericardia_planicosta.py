"""
Procedural Venericardia planicosta (an Eocene carditid clam of Europe and North America) for map
colonies (Fixed).

A heavy, thick, swollen clam 8-12 cm across, rounded-triangular and a little oblique, with the
beak curled forward and about 20 broad, flat-topped radial ribs separated by narrow grooves; the
shell cream to light brown. It lived shallowly dug into the sand of warm Eocene seas, filtering
water: three shells standing in the sand. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/venericardia_planicosta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/VenericardiaPlanicosta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "VenericardiaPlanicosta"
RIB = (0.88, 0.80, 0.64)
GROOVE = (0.48, 0.38, 0.26)
BROWN = (0.62, 0.48, 0.32)
BEAK = (0.94, 0.90, 0.80)

UMBO = (-0.18, 0.44)
OUT = sh.outline_from_pts([(-0.20, 0.46), (-0.36, 0.30), (-0.46, 0.04), (-0.38, -0.26), (-0.10, -0.42), (0.22, -0.40),
                           (0.44, -0.20), (0.48, 0.06), (0.32, 0.28), (0.04, 0.42)])
RIBS = 40.0


def rib(u, v):
    w = 0.5 + 0.5 * math.cos(math.atan2(u - UMBO[0], -(v - UMBO[1])) * RIBS)
    return nh.smoothstep(0.15, 0.45, w)    # broad flat tops, narrow grooves


def sculpt(u, v, t):
    return 0.03 * rib(u, v) * nh.smoothstep(0.08, 0.35, t)


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    c = nh.lerp(GROOVE, RIB, rib(u, v))
    c = nh.lerp(c, BROWN, 0.45 * nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.sin(d * 36 + noise.noise(p * 5))))
    c = nh.lerp(c, BEAK, nh.smoothstep(0.12, 0.03, d))
    return nh.lerp(c, (0.30, 0.22, 0.14), nh.smoothstep(0.02, 0.008, abs(p.x)))


def build():
    mb = nh.MeshBuilder()
    sh.sand(mb, 0.95, ((0.62, 0.58, 0.46), (0.72, 0.68, 0.56)))
    for x, y, yaw, sink, k in ((0.0, -0.12, -40, 0.10, 1.0), (-0.48, 0.30, 35, 0.16, 0.75), (0.46, 0.34, -130, 0.12, 0.8)):
        m = (Matrix.Translation((x, y, 0.40 * k - sink)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(-6), 4, "Y") @ Matrix.Scale(k * 0.8, 4))
        sh.clam(mb, m, OUT, 0.22, col, peak=(-0.16, 0.40), power=0.45, sculpt=sculpt, n_r=10, n_a=100, inner=False)
    return sh.finish_buried(mb, NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
