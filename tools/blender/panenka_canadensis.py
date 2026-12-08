"""
Procedural Panenka canadensis (a Devonian bivalve of eastern North America, family
Praecardiidae) for map colonies (Fixed).

Big, round, strongly swollen thin-shelled clams about 6-8 cm across with the beaks in the middle
of the hinge, covered by many fine, crowded radial ribs. They lay reclined on the soft mud of
the Devonian sea floor on one valve, the gape just clear of the mud, filtering water: three
shells tilted on a patch of grey mud. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/panenka_canadensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PanenkaCanadensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PanenkaCanadensis"
SHELL = (0.80, 0.74, 0.62)
GROOVE = (0.50, 0.44, 0.36)
BAND = (0.62, 0.52, 0.40)
BEAK = (0.90, 0.86, 0.76)

UMBO = (0.0, 0.47)
OUT = sh.outline_from_pts([(0.0, 0.50), (-0.24, 0.44), (-0.44, 0.24), (-0.50, -0.02), (-0.40, -0.30),
                           (-0.14, -0.46), (0.14, -0.46), (0.40, -0.30), (0.50, -0.02), (0.44, 0.24), (0.24, 0.44)])
RIBS = 40.0


def rib(u, v):
    return sh.radial(u, v, UMBO, RIBS)


def sculpt(u, v, t):
    return 0.012 * rib(u, v) * nh.smoothstep(0.1, 0.4, t)


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    c = nh.lerp(GROOVE, SHELL, nh.smoothstep(0.25, 0.75, rib(u, v)))
    c = nh.lerp(c, BAND, 0.5 * nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.sin(d * 26 + noise.noise(p * 5))))
    c = nh.lerp(c, BEAK, nh.smoothstep(0.14, 0.04, d))
    return nh.lerp(c, (0.30, 0.26, 0.22), nh.smoothstep(0.02, 0.008, abs(p.x)))


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 0.95, ((0.32, 0.31, 0.29), (0.44, 0.42, 0.39)))
    for x, y, yaw, lean, k in ((0.05, -0.25, -30, 60, 1.0), (-0.50, 0.35, 60, 55, 0.7), (0.45, 0.40, -120, 62, 0.75)):
        m = (Matrix.Translation((x, y, 0.20 * k)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Scale(k * 0.75, 4))
        sh.clam(mb, m, OUT, 0.24, col, peak=(0.0, 0.40), power=0.45, sculpt=sculpt, n_r=9, n_a=120, inner=False)
    return sh.finish_buried(mb, NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
