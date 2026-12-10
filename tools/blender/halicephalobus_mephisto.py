"""
The devil's worm (Halicephalobus mephisto), a half-millimetre nematode from hot water in
fractures deep in South African gold mines: a short, stout, glassy-white worm with a
blunt head and a tapering tail, lying curled (it grazes the bacterial film on quartz rock;
only the worm is modelled). Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/DevilsWorm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector  # noqa: E402

WORM = (0.94, 0.92, 0.86)
GUT = (0.76, 0.66, 0.46)


def build():
    mb = nh.MeshBuilder()
    R = 0.055
    ctrl = [Vector((-0.45, -0.35, -0.02)), Vector((-0.15, -0.45, -0.02)), Vector((0.15, -0.30, -0.02)),
            Vector((0.30, 0.00, -0.02)), Vector((0.15, 0.25, -0.02)), Vector((-0.12, 0.28, -0.02)),
            Vector((-0.25, 0.12, -0.02))]
    ctrl = [p + Vector((0, 0, 0.0)) for p in ctrl]

    def col(t, co, n, k):
        c = nh.lerp(WORM, GUT, 0.35 * max(0.0, n.z)) if 0.2 < t < 0.8 else WORM
        return wm.annuli(c, k, 3, 0.94)
    wm.worm(mb, ctrl, lambda t: R * wm.taper(t, 0.05, 0.25, 0.55, 0.05, 1.3), col, rings=140, sides=10)
    return ec.centre(mb.to_object("DevilsWorm", roughness=0.35))


if __name__ == "__main__":
    nh.run(build, "DevilsWorm", background=(0.08, 0.06, 0.05), views=((35, 45), (0, 85)))
