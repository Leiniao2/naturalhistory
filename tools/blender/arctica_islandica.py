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

UMBO = (-0.16, 0.44)
OUT = sh.outline_from_pts([(-0.20, 0.46), (-0.40, 0.30), (-0.49, 0.02), (-0.38, -0.28), (-0.06, -0.40),
                           (0.30, -0.33), (0.49, -0.06), (0.44, 0.20), (0.18, 0.38)])


def col(p, n):
    d = sh.dist(p.y, p.z, UMBO)
    g = 0.5 + 0.5 * math.sin(d * 48 + noise.noise(p * 8))
    c = nh.lerp(CHESTNUT, BLACK, 0.75 * nh.smoothstep(0.15, 0.7, d))
    c = nh.lerp(c, (0.42, 0.26, 0.12), 0.55 * nh.smoothstep(0.75, 1.0, g))
    c = nh.lerp(c, CHALK, nh.smoothstep(0.16, 0.06, d))
    return nh.lerp(c, BLACK, nh.smoothstep(0.02, 0.008, abs(p.x)))


def quahog(mb, m, siphon=True):
    sh.clam(mb, m, OUT, 0.21, col, peak=(-0.12, 0.26), power=0.5, n_r=16, n_a=34, inner=False)
    if siphon:
        base = m @ Vector((0, 0.40, 0.08))
        tip_dir = (m.to_3x3() @ Vector((0, 0.7, 0.5))).normalized()
        sh.siphons(mb, base, tip_dir, 0.22 * m.to_scale().x, 0.05 * m.to_scale().x, SIPHON, SIPHON_TIP)


def build():
    mb = nh.MeshBuilder()
    # buried: posterior end (+Y) up, mostly below the sea floor (cut off by finish_buried)
    for x, y, yaw, k in ((-0.30, -0.10, 20, 0.85), (0.32, 0.30, -150, 0.75)):
        m = (Matrix.Translation((x, y, -0.16)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(60), 4, "X") @ Matrix.Scale(k, 4))
        quahog(mb, m)
    # one washed out, resting on its ventral margin
    m = (Matrix.Translation((0.20, -0.30, 0.26)) @ Matrix.Rotation(math.radians(-60), 4, "Z") @
         Matrix.Rotation(math.radians(-12), 4, "Y") @ Matrix.Scale(0.65, 4))
    quahog(mb, m, siphon=False)
    return sh.finish_buried(mb, NAME, roughness=0.45)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
