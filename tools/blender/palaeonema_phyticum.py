"""
Palaeonema phyticum, the oldest known nematode, from the Early Devonian Rhynie hot-spring
wetland: a small, slender, smooth amber-cream worm half out of a breathing pore (stoma) on
the leafless green stem of the early land plant Aglaophyton, in which it lived and fed.
The stem segment forks once and carries a few stomata as dark slits on pale guard cells.
Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/Palaeonema.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

STEM = (0.36, 0.52, 0.20)
STEM_D = (0.26, 0.40, 0.14)
GUARD = (0.70, 0.78, 0.46)
PORE = (0.08, 0.10, 0.05)
WORM = (0.90, 0.80, 0.60)
WORM_D = (0.72, 0.58, 0.36)
SR = 0.12


def build():
    mb = nh.MeshBuilder()

    def stem_col(co, n):
        return nh.lerp(STEM, STEM_D, 0.5 + 0.5 * noise.noise(Vector((co.x * 20, co.y * 3, co.z * 20))))
    main = [Vector((0, 1.0, -0.2)), Vector((0, 0.3, -0.2)), Vector((0, -0.2, -0.2))]
    mb.add(nh.tube(main, [SR, SR, SR * 0.95], sides=16), stem_col)
    for s in (-1, 1):
        br = [Vector((0, -0.15, -0.2)), Vector((s * 0.18, -0.55, -0.2)), Vector((s * 0.30, -1.0, -0.2))]
        mb.add(nh.tube(br, [SR * 0.9, SR * 0.8, SR * 0.7], sides=14), stem_col)
    # stomata on top of the main stem
    stomata = [Vector((0.0, 0.55, -0.2 + SR)), Vector((0.06, 0.1, -0.2 + SR * 0.98)),
               Vector((-0.08, 0.80, -0.2 + SR * 0.96))]
    for p in stomata:
        mb.add(nh.ellipsoid(p, (0.035, 0.06, 0.012), subdivisions=2), GUARD)
        mb.add(nh.ellipsoid(p + Vector((0, 0, 0.008)), (0.012, 0.045, 0.008), subdivisions=1), PORE)
    # the worm coming out of the first stoma, arching over the stem
    p = stomata[0]
    ctrl = [p + Vector((0.55, -0.70, 0.04)), p + Vector((0.42, -0.30, 0.18)), p + Vector((0.14, -0.14, 0.16)),
            p + Vector((0.02, -0.03, 0.05)), p + Vector((0, 0, -0.02))]
    R = 0.05

    def col(t, co, n, k):
        return wm.annuli(nh.lerp(WORM, WORM_D, 0.3 * max(0.0, n.z) if t > 0.15 else 0.0), k, 3, 0.94)
    wm.worm(mb, ctrl, lambda t: R * wm.taper(t, 0.06, 0.04, 0.5, 0.9), col, rings=100, sides=10)
    return ec.centre(mb.to_object("Palaeonema", roughness=0.4))


if __name__ == "__main__":
    nh.run(build, "Palaeonema", background=(0.10, 0.14, 0.12), views=((35, 40), (90, 15)))
