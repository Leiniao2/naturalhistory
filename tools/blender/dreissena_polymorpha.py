"""
Procedural Dreissena polymorpha (zebra mussel, native to the Black and Caspian Sea basins,
invasive in Europe and North America) for map colonies (Fixed).

A dense crust of small mussels, 2-3 cm long, covering a stone on a lake or river bed: each
shell a pointed triangle with a flat underside and a sharp keel, cream to tan crossed by the
dark brown zigzag stripes that give it its name, glued on by byssus threads and packed so
thickly that they grow on top of one another. Pivot on the bed, facing -Y.

Usage:
  blender --background --python tools/blender/dreissena_polymorpha.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DreissenaPolymorpha.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "DreissenaPolymorpha"
CREAM = (0.92, 0.84, 0.62)
BROWN = (0.16, 0.10, 0.05)
UMBO = (-0.50, 0.0)
# a triangle: pointed beak in front (-u), straight ventral side below (-v), keeled hump above
OUT = sh.outline_from_pts([(-0.52, -0.02), (-0.30, -0.16), (0.10, -0.20), (0.42, -0.14), (0.50, 0.02),
                           (0.38, 0.16), (0.10, 0.26), (-0.30, 0.12)])


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    ang = math.atan2(v, u - UMBO[0])
    tri = abs(((ang * 6 / math.pi) % 2) - 1)          # zigzag across the shell
    zig = math.sin(d * 19 + 1.8 * tri + 0.6 * noise.noise(p * 6))
    c = nh.lerp(CREAM, BROWN, nh.smoothstep(0.0, 0.25, zig))
    return nh.lerp(c, BROWN, nh.smoothstep(0.02, 0.008, abs(p.x)))


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(11)
    sh.mud(mb, 0.95, ((0.36, 0.33, 0.26), (0.48, 0.44, 0.34)))
    sh.rock(mb, (0.0, 0.0, 0.0), (0.62, 0.52, 0.30), (0.50, 0.48, 0.44), (0.34, 0.32, 0.30), seed=7)
    n = 0
    tries = 0
    placed = []
    while n < 15 and tries < 400:
        tries += 1
        a = rnd.uniform(0, math.tau)
        r = math.sqrt(rnd.random()) * 0.95
        x, y = r * math.cos(a) * 0.62, r * math.sin(a) * 0.52
        if any((Vector((x, y)) - q).length < 0.15 for q in placed):
            continue
        placed.append(Vector((x, y)))
        z = 0.30 * math.sqrt(max(0.0, 1 - r * r)) + 0.03
        tilt = math.atan2(r, max(0.05, 1 - r)) * 0.9      # follow the slope of the stone
        k = rnd.uniform(0.15, 0.21)
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @
             Matrix.Rotation(-tilt, 4, "Y") @ Matrix.Rotation(rnd.uniform(-1.2, 1.2), 4, "Z") @
             Matrix.Rotation(math.radians(70), 4, "Y") @ Matrix.Scale(k * 2.0, 4))
        sh.clam(mb, m, OUT, 0.13, col, peak=(-0.35, 0.05), power=0.45, n_r=6, n_a=24, inner=False)
        n += 1
    return sh.finish_fixed(mb, NAME, roughness=0.45)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
