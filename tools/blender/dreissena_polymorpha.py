"""
Procedural Dreissena polymorpha (zebra mussel, native to the Black and Caspian Sea basins,
invasive in Europe and North America) for map colonies (Fixed).

A dense, low clump of small mussels, 2-3 cm long, as they crust a lake or river bed: each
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
UMBO = (-0.52, -0.10)
# a triangle: pointed terminal beak at the front-bottom corner (-u, -v), nearly straight ventral
# side below, dorsal margin rising to an angle behind the middle, rounded posterior (L:H ~2:1)
OUT = sh.outline_from_pts([(-0.54, -0.11), (-0.25, -0.17), (0.15, -0.18), (0.44, -0.12), (0.52, 0.01),
                           (0.42, 0.14), (0.14, 0.23), (-0.22, 0.08)])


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
        z = 0.08 * math.sqrt(max(0.0, 1 - r * r)) + 0.03   # a low mound, piled on one another
        tilt = math.atan2(r, max(0.05, 1 - r)) * 0.3      # lean outward a little
        k = rnd.uniform(0.15, 0.21)
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @
             Matrix.Rotation(-tilt, 4, "Y") @ Matrix.Rotation(rnd.uniform(-1.2, 1.2), 4, "Z") @
             Matrix.Rotation(math.radians(70), 4, "Y") @ Matrix.Scale(k * 2.0, 4))
        sh.clam(mb, m, OUT, 0.16, col, peak=(-0.38, -0.06), power=0.35, n_r=6, n_a=32, inner=False)
        n += 1
    return sh.finish_buried(mb, NAME, roughness=0.45)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
