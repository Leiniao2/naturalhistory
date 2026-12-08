"""
Procedural Platyceramus platinus (a giant inoceramid clam of the Late Cretaceous Western Interior
Seaway of North America) for map colonies (Fixed).

The largest bivalve known, up to 3 metres across: a huge, thin, almost flat, roundish shell with
a short straight hinge and broad concentric undulations (rugae), grey-white with a pearly sheen,
lying on the soft chalky sea floor with its valves slightly agape. Small fish sheltered inside
the shells, and their fossils are found there: a few little silvery fish dart out of the gape.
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
UMBO = (-0.10, 0.62)
OUT = sh.outline_from_pts([(-0.10, 0.64), (-0.45, 0.56), (-0.72, 0.30), (-0.80, -0.05), (-0.68, -0.42), (-0.32, -0.66),
                           (0.10, -0.70), (0.48, -0.52), (0.72, -0.18), (0.72, 0.18), (0.50, 0.46), (0.20, 0.62)])
FISH = (0.70, 0.74, 0.78)
FISH_BACK = (0.30, 0.38, 0.44)


def ruga(u, v):
    return 0.5 + 0.5 * math.cos(sh.dist(u, v, UMBO) * 38 + 0.3 * noise.noise(Vector((u, v, 0)) * 3))


def sculpt(u, v, t):
    return 0.035 * ruga(u, v) * nh.smoothstep(0.05, 0.3, t)


def col(p, n):
    u, v = p.x, p.y
    c = nh.lerp(TROUGH, SHELL, nh.smoothstep(0.1, 0.8, ruga(u, v)))
    c = nh.lerp(c, PEARL, 0.4 * max(0.0, noise.noise(p * 6)))
    g = 0.5 + 0.5 * math.sin(sh.dist(u, v, UMBO) * 220)
    return tuple(x * (0.95 + 0.05 * g) for x in c)


def fish(mb, at, yaw, L):
    m = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    body = nh.ellipsoid((0, 0, 0), (L * 0.16, L * 0.5, L * 0.2), subdivisions=2)
    nh.transform(body, m)
    mb.add(body, lambda co, n: nh.lerp(FISH, FISH_BACK, nh.smoothstep(at.z - L * 0.02, at.z + L * 0.15, co.z)))
    tail = nh.flat_panel([(0, L * 0.45, 0), (0, L * 0.75, L * 0.18), (0, L * 0.68, 0), (0, L * 0.75, -L * 0.18)],
                         thickness=L * 0.02)
    nh.transform(tail, Matrix.Rotation(math.pi / 2, 4, "Y"))
    nh.transform(tail, Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Identity(4))
    nh.transform(tail, m)
    mb.add(tail, FISH_BACK)
    for s in (-1, 1):
        mb.add(nh.ellipsoid(tuple(m @ Vector((s * L * 0.12, -L * 0.32, L * 0.05))), (L * 0.05,) * 3, subdivisions=1),
               (0.02, 0.02, 0.02))


def build():
    mb = nh.MeshBuilder()
    sh.mud(mb, 1.05, ((0.42, 0.42, 0.38), (0.52, 0.51, 0.46)))
    m = Matrix.Translation((0, 0.05, 0.05))
    sh.clam(mb, m, OUT, 0.10, col, infl2=0.05, peak=(-0.08, 0.55), power=0.7, sculpt=sculpt, kind="lay",
            gape=math.radians(5), hinge=(0.0, 0.62), n_r=26, n_a=48)
    for at, yaw, L in (((-0.15, -0.80, 0.08), 0.3, 0.16), ((0.20, -0.86, 0.12), -0.2, 0.13),
                       ((0.42, -0.62, 0.07), -0.7, 0.12)):
        fish(mb, Vector(at), yaw, L)
    return sh.finish_fixed(mb, NAME, roughness=0.5)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
