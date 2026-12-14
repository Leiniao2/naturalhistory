"""
Palaeonema phyticum, the oldest known nematode, from the Early Devonian Rhynie hot-spring
wetland: a slender (about 25 times as long as wide), smooth amber-cream enoplid roundworm with
fine cuticular striations, a blunt head and a conical pointed tail, in the S-bend nematodes
take when they move. It lived and fed in the breathing pores (stomata) of the early land plant
Aglaophyton (the plant is not modelled).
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

    # a slender enoplid roundworm (length ~25x its width), in the loose S-bend nematodes
    # take when they thrash: blunt rounded head end (at -Y), even body, conical pointed tail
    ctrl = [Vector(c) for c in ((0.10, -0.62, 0.02), (-0.10, -0.42, 0.05), (-0.20, -0.18, 0.07),
                                (-0.05, 0.02, 0.06), (0.18, 0.18, 0.04), (0.22, 0.40, 0.03),
                                (0.06, 0.58, 0.02), (-0.14, 0.66, 0.0))]
    R = 0.040

    def col(t, co, n, k):
        c = nh.lerp(WORM, WORM_D, 0.3 * max(0.0, n.z))
        c = nh.lerp(c, WORM_D, 0.5 * (1 - nh.smoothstep(0.0, 0.05, t)))   # darker buccal end
        c = nh.lerp(c, WORM_D, 0.25 * nh.smoothstep(0.25, 0.75, t) * (1 - nh.smoothstep(0.75, 0.9, t)))  # gut shows through
        return wm.annuli(c, k, 2, 0.95)        # fine cuticular striation
    wm.worm(mb, ctrl, lambda t: R * wm.taper(min(t, 1.0), 0.035, 0.16, 0.55, 0.06, 1.0) * (1 - 0.25 * nh.smoothstep(0.84, 1.0, t)), col, rings=240, sides=12)
    return ec.centre(mb.to_object("Palaeonema", roughness=0.4))


if __name__ == "__main__":
    nh.run(build, "Palaeonema", background=(0.10, 0.14, 0.12), views=((35, 40), (90, 15)))
