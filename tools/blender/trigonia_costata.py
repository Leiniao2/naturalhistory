"""
Procedural Trigonia costata (a Middle Jurassic trigoniid clam of Europe) for map colonies (Fixed).

Thick, three-cornered shells 5-7 cm long: a high beak curled back at the front, a rounded front
and lower margin, and a straight back edge running to a squared-off hind end. The flank carries
strong, rounded concentric ribs (costae) that stop at a sharp keel; behind the keel lies a flat
area with fine radial ribs. Trigoniids dug shallowly in clean sand with a strong foot, as their
living relative Neotrigonia does: three shells set as if half sunk in sand
(cut flat at the sea-floor level; no sand modelled, only the animals). Pivot on the sea floor,
facing -Y.

Usage:
  blender --background --python tools/blender/trigonia_costata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TrigoniaCostata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "TrigoniaCostata"
SHELL = (0.66, 0.46, 0.28)
COSTA = (0.86, 0.70, 0.48)
AREA = (0.52, 0.38, 0.26)
BEAK = (0.90, 0.80, 0.62)

UMBO = (-0.20, 0.42)
TIP = (0.58, 0.04)
OUT = sh.outline_from_pts([(-0.22, 0.44), (-0.40, 0.22), (-0.46, -0.06), (-0.32, -0.28), (-0.02, -0.36), (0.30, -0.26),
                           (0.52, -0.08), (0.60, 0.04), (0.50, 0.14), (0.20, 0.28), (0.0, 0.38)])


def keel(u, v):
    """Signed distance from the keel line (beak to the hind corner): > 0 behind/above it."""
    du, dv = TIP[0] - UMBO[0], TIP[1] - UMBO[1]
    L = math.hypot(du, dv)
    return ((u - UMBO[0]) * dv - (v - UMBO[1]) * du) / L * -1.0


def costae(u, v):
    return max(0.0, math.cos(sh.dist(u, v, UMBO) * 62)) ** 1.5


def fine(u, v):
    return 0.5 + 0.5 * math.cos(math.atan2(u - UMBO[0], -(v - UMBO[1])) * 60)


def sculpt(u, v, t):
    k = keel(u, v)
    flank = nh.smoothstep(0.02, -0.02, k)
    return (0.028 * costae(u, v) * flank + 0.006 * fine(u, v) * (1 - flank)) * nh.smoothstep(0.05, 0.25, t) \
        - 0.03 * (1 - flank) * nh.smoothstep(0.0, 0.15, k) \
        + 0.022 * math.exp(-(k / 0.025) ** 2) * nh.smoothstep(0.03, 0.2, t)   # raised marginal carina


def col(p, n):
    u, v = p.y, p.z
    k = keel(u, v)
    flank = nh.smoothstep(0.02, -0.02, k)
    c = nh.lerp(SHELL, COSTA, nh.smoothstep(0.2, 0.8, costae(u, v)))
    c = nh.lerp(nh.lerp(AREA, SHELL, 0.6 * fine(u, v)), c, flank)
    c = nh.lerp(c, BEAK, nh.smoothstep(0.12, 0.03, sh.dist(u, v, UMBO)))
    c = tuple(x * (0.92 + 0.1 * noise.noise(p * 10)) for x in c)
    return nh.lerp(c, (0.30, 0.20, 0.12), nh.smoothstep(0.02, 0.008, abs(p.x)))


def build():
    mb = nh.MeshBuilder()
    for x, y, yaw, sink, k in ((0.0, -0.12, -35, 0.10, 1.0), (-0.45, 0.32, 40, 0.14, 0.75), (0.46, 0.34, -140, 0.12, 0.8)):
        m = (Matrix.Translation((x, y, 0.36 * k - sink)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(-8), 4, "Y") @ Matrix.Scale(k * 0.85, 4))
        sh.clam(mb, m, OUT, 0.25, col, peak=(-0.16, 0.36), power=0.5, sculpt=sculpt, n_r=32, n_a=44, inner=False)
    return sh.finish_buried(mb, NAME, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
