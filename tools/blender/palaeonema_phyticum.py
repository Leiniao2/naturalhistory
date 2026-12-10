"""
Palaeonema phyticum, the oldest known nematode, from the Early Devonian Rhynie hot-spring
wetland: a small, slender, smooth amber-cream worm, arched as if crawling out of a breathing
pore (stoma) of the early land plant Aglaophyton, in which it lived and fed (the plant is
not modelled).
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
from mathutils import Vector  # noqa: E402

WORM = (0.90, 0.80, 0.60)
WORM_D = (0.72, 0.58, 0.36)
SR = 0.12


def build():
    mb = nh.MeshBuilder()

    # the worm, arched as it was when coming out of a stoma (the plant stem is not modelled)
    p = Vector((0.0, 0.55, -0.2 + SR))
    ctrl = [p + Vector((0.55, -0.70, 0.04)), p + Vector((0.42, -0.30, 0.18)), p + Vector((0.14, -0.14, 0.16)),
            p + Vector((0.02, -0.03, 0.05)), p + Vector((0, 0, -0.02))]
    R = 0.05

    def col(t, co, n, k):
        return wm.annuli(nh.lerp(WORM, WORM_D, 0.3 * max(0.0, n.z) if t > 0.15 else 0.0), k, 3, 0.94)
    wm.worm(mb, ctrl, lambda t: R * wm.taper(t, 0.06, 0.04, 0.5, 0.9), col, rings=100, sides=10)
    return ec.centre(mb.to_object("Palaeonema", roughness=0.4))


if __name__ == "__main__":
    nh.run(build, "Palaeonema", background=(0.10, 0.14, 0.12), views=((35, 40), (90, 15)))
