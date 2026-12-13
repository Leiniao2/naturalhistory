"""
Procedural Platyceramus platinus (a giant inoceramid clam of the Late Cretaceous Western Interior
Seaway of North America) for map colonies (Fixed).

The largest bivalve known, up to 3 metres across: a huge, thin, almost flat, roundish shell with
a short straight hinge and broad concentric undulations (rugae), grey-white with a pearly sheen,
lying on the soft chalky sea floor with its valves slightly agape.
Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/platyceramus_platinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PlatyceramusPlatinus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PlatyceramusPlatinus"
SHELL = (0.88, 0.84, 0.74)
TROUGH = (0.56, 0.50, 0.42)
PEARL = (0.86, 0.84, 0.90)
# umbo at the front end of a long straight hinge (dorsal edge, +v); a rounded-subquadrate disc
UMBO = (0.45, 0.67)
OUT = sh.outline_from_pts([(0.42, 0.68), (0.10, 0.665), (-0.25, 0.645), (-0.56, 0.58), (-0.78, 0.36), (-0.86, 0.0),
                           (-0.79, -0.38), (-0.53, -0.64), (-0.12, -0.76), (0.28, -0.71), (0.58, -0.46), (0.69, -0.08),
                           (0.67, 0.30), (0.57, 0.58)])


def ruga(u, v):
    return 0.5 + 0.5 * math.cos(sh.dist(u, v, UMBO) * 60 + 0.3 * noise.noise(Vector((u, v, 0)) * 3))


def sculpt(u, v, t):
    return 0.02 * ruga(u, v) * nh.smoothstep(0.05, 0.3, t)


def col(p, n):
    u, v = p.x, p.y
    c = nh.lerp(TROUGH, SHELL, nh.smoothstep(0.1, 0.8, ruga(u, v)))
    c = nh.lerp(c, PEARL, 0.4 * max(0.0, noise.noise(p * 6)))
    g = 0.5 + 0.5 * math.sin(sh.dist(u, v, UMBO) * 220)
    return tuple(x * (0.95 + 0.05 * g) for x in c)


def build():
    mb = nh.MeshBuilder()
    m = Matrix.Translation((0, 0.05, 0.05))
    sh.clam(mb, m, OUT, 0.10, col, infl2=0.05, peak=(0.30, 0.45), power=0.7, sculpt=sculpt, kind="lay",
            gape=math.radians(2.5), hinge=(0.0, 0.66), n_r=44, n_a=56)
    return sh.finish_fixed(mb, NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
