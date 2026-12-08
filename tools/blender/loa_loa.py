"""
African eye worm (Loa loa), an adult female: a long, very slender, milky-white filarial worm
studded with tiny rounded cuticular bosses, its blunt head and short rounded tail; shown in
the wide wandering loops it makes as it migrates under the skin (and across the eye).
Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/EyeWorm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.95, 0.94, 0.90)
SHADE = (0.80, 0.78, 0.74)
BOSS = (0.88, 0.85, 0.78)
R = 0.026


def build():
    mb = nh.MeshBuilder()
    ctrl = [Vector((0.0, -1.0, 0.0)), Vector((0.35, -0.75, 0.05)), Vector((0.45, -0.30, 0.0)),
            Vector((0.10, -0.05, 0.08)), Vector((-0.35, -0.20, 0.02)), Vector((-0.55, 0.15, 0.0)),
            Vector((-0.30, 0.50, 0.05)), Vector((0.20, 0.45, 0.0)), Vector((0.45, 0.75, 0.04)),
            Vector((0.25, 1.0, 0.0))]

    def col(t, co, n, k):
        return wm.annuli(nh.lerp(BODY, SHADE, 0.4 * max(0.0, -n.z)), k, 3, 0.95)
    pts, fr = wm.worm(mb, ctrl, lambda t: R * wm.taper(t, 0.02, 0.03, 0.6, 0.55), col, rings=320, sides=8)
    for i in range(60):
        t = 0.06 + i / 60 * 0.88
        c, d, side, up = fr(t)
        a = i * 2.4
        o = side * math.cos(a) + up * math.sin(a)
        mb.add(nh.ellipsoid(c + o * R * 0.95, (R * 0.32,) * 3, subdivisions=1), BOSS)
    return ec.centre(mb.to_object("EyeWorm", roughness=0.3))


if __name__ == "__main__":
    nh.run(build, "EyeWorm", background=(0.20, 0.12, 0.10), views=((0, 85), (35, 30)))
