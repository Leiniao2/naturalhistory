"""
Procedural Arctica islandica (ocean quahog, North Atlantic; the longest-lived animal known,
one shell 507 years old) for map colonies (Fixed).

Thick, rounded clams about 10 cm across with a forward-curled beak, covered in a glossy
black-brown skin (periostracum) banded by fine growth lines, worn chalky at the beak. They live
buried in the sand with only the two short, fringed siphons showing at the surface: two set
at that angle (cut flat at the sea-floor level, no sand modelled), one lying unearthed beside
them. Only the animals are modelled. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/arctica_islandica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArcticaIslandica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "ArcticaIslandica"
BLACK = (0.08, 0.06, 0.04)
CHESTNUT = (0.36, 0.20, 0.08)
CHALK = (0.82, 0.78, 0.70)
SIPHON = (0.80, 0.62, 0.42)
SIPHON_TIP = (0.45, 0.30, 0.18)

UMBO = (-0.14, 0.45)
# Measured on the Naturalis valve set (Commons "Arctica_islandica_01/02"): L 1.00, H 0.90, umbo 0.36
# of the length from the anterior end; subtriangular-oval with a short steep anterior-dorsal slope
# (lunule) and a long, gently sloping posterior-dorsal margin; ventral margin a broad even curve.
OUT = sh.outline_from_pts([(-0.14, 0.45), (-0.27, 0.36), (-0.42, 0.22), (-0.50, 0.02), (-0.44, -0.24),
                           (-0.24, -0.40), (0.04, -0.45), (0.30, -0.37), (0.46, -0.17), (0.50, 0.04),
                           (0.40, 0.22), (0.16, 0.39)])
INFL = 0.31           # each valve ~0.29 L deep: the closed shell is ~0.58 L thick (dorsal view 0.57-0.60)
PEAK = (-0.11, 0.20)  # deepest point a third down from the umbo (anterior and dorsal views)


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 52 + 0.35 * noise.noise(p * 6))
    c = nh.lerp(CHESTNUT, BLACK, 0.75 * nh.smoothstep(0.15, 0.7, d))
    c = nh.lerp(c, (0.42, 0.26, 0.12), 0.55 * nh.smoothstep(0.75, 1.0, g))
    ring = max(0.0, math.cos(d * 19 + 0.6)) ** 8 * nh.smoothstep(0.2, 0.55, d)  # winter checks
    c = nh.lerp(c, (0.50, 0.34, 0.18), 0.6 * ring)
    c = nh.lerp(c, CHALK, nh.smoothstep(0.17, 0.05, d))
    return nh.lerp(c, BLACK, nh.smoothstep(0.02, 0.008, abs(p.x)))


def growth(u, v, t):
    """Raised growth checks: fine lines plus a few heavier winter rings toward the margin."""
    d = sh.dist(u, v, UMBO)
    fine = max(0.0, math.cos(d * 70)) ** 4 * 0.0035
    heavy = max(0.0, math.cos(d * 19 + 0.6)) ** 8 * 0.012 * nh.smoothstep(0.2, 0.55, d)
    return fine + heavy


def beak(bm):
    """Curl the umbo forward (prosogyrate) and in toward the other valve, raised above the hinge."""
    for v in bm.verts:
        x, u, w = v.co.x, v.co.y, v.co.z
        s = nh.smoothstep(0.20, 0.46, w) * math.exp(-((u - UMBO[0]) / 0.18) ** 2)
        v.co.y = u - 0.09 * s
        v.co.z = w + 0.035 * s
        v.co.x = x * (1.0 - 0.35 * s)


def quahog(mb, m, siphon=True):
    inv = m.inverted()
    for side in (1, -1):
        bm = sh.valve(OUT, INFL, side, PEAK, 0.85, growth, "stand", n_r=20, n_a=36, inner=False)
        beak(bm)
        nh.transform(bm, m)
        mb.add(bm, (lambda co, n, inv=inv: col(inv @ co, n)))
    if siphon:
        base = m @ Vector((0, 0.42, 0.06))
        tip_dir = (m.to_3x3() @ Vector((0, 0.7, 0.5))).normalized()
        sh.siphons(mb, base, tip_dir, 0.20 * m.to_scale().x, 0.05 * m.to_scale().x, SIPHON, SIPHON_TIP)


def build():
    mb = nh.MeshBuilder()
    # buried: posterior end (+Y) up, mostly below the sea floor (cut off by finish_buried)
    for x, y, yaw, k in ((-0.34, -0.02, 20, 0.80), (0.30, 0.36, -150, 0.70)):
        m = (Matrix.Translation((x, y, -0.18)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(60), 4, "X") @ Matrix.Scale(k, 4))
        quahog(mb, m)
    # one washed out, lying on its left valve (how the map sees the classic clam outline from above)
    m = (Matrix.Translation((0.16, -0.30, 0.262)) @ Matrix.Rotation(math.radians(-35), 4, "Z") @
         Matrix.Rotation(math.radians(84), 4, "Y") @ Matrix.Scale(0.85, 4))
    quahog(mb, m, siphon=False)
    return sh.finish_buried(mb, NAME, roughness=0.38)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
