"""
Procedural Daonella lommeli (a Middle Triassic "flat clam" of the Alps and the Tethys Ocean)
for map colonies (Fixed).

Thin, almost flat, half-moon shells 5-10 cm wide with a long straight hinge, the small beak in
its middle, and fine radial ribs grouped in bundles fanning out to the curved margin. They lay
in great numbers on dark, poorly oxygenated muddy sea floors, where their shells pave whole
layers of rock: a few overlapping shells. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/daonella_lommeli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaonellaLommeli.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "DaonellaLommeli"
SHELL = (0.78, 0.72, 0.60)
GROOVE = (0.46, 0.42, 0.36)
BEAK = (0.62, 0.56, 0.46)

UMBO = (0.0, 0.30)
OUT = sh.outline_from_pts([(0.0, 0.31), (-0.30, 0.31), (-0.52, 0.29), (-0.60, 0.12), (-0.54, -0.12), (-0.34, -0.32),
                           (0.0, -0.40), (0.34, -0.32), (0.54, -0.12), (0.60, 0.12), (0.52, 0.29), (0.30, 0.31)])


def rib(u, v):
    a = math.atan2(u - UMBO[0], -(v - UMBO[1]))
    # ~18 low radial rib bundles across the fan, each a flat-topped ridge split by a narrow
    # furrow (the fine riblets within a bundle are below mesh resolution: n_a=100 samples)
    k = 0.5 + 0.5 * math.cos(a * 36)
    return k ** 0.6 * (1.0 - 0.35 * math.exp(-((math.cos(a * 18) * 3.0) ** 2)))


def sculpt(u, v, t):
    d = sh.dist(u, v, UMBO)
    growth = 0.0015 * (0.5 + 0.5 * math.sin(d * 60)) * nh.smoothstep(0.35, 0.05, d)   # concentric wrinkles near the beak
    return 0.0045 * rib(u, v) * nh.smoothstep(0.1, 0.5, t) + growth


def col(p, n):
    u, v = p.x, p.y
    d = sh.dist(u, v, UMBO)
    c = nh.lerp(GROOVE, SHELL, nh.smoothstep(0.1, 0.6, rib(u, v)))
    c = nh.lerp(c, GROOVE, 0.35 * nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.sin(d * 34 + noise.noise(p * 4))))
    return nh.lerp(c, BEAK, nh.smoothstep(0.10, 0.02, d))


def build():
    mb = nh.MeshBuilder()
    spots = [(0.0, -0.05, 0.030, 0, 0, 1.0), (-0.45, 0.28, 0.036, 50, 4, 0.75), (0.45, 0.30, 0.040, -40, -5, 0.8),
             (-0.40, -0.40, 0.030, -15, 3, 0.6), (0.42, -0.38, 0.034, 30, 6, 0.65)]
    for x, y, z, yaw, tilt, k in spots:
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(k * 0.8, 4))
        sh.clam(mb, m, OUT, 0.035, col, infl2=0.012, peak=(0.0, 0.29), power=0.8, sculpt=sculpt, kind="lay",
                n_r=7, n_a=100, inner=False)
    return sh.finish_buried(mb, NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
