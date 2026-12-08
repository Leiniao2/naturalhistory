"""
Spinochordodes tellinii, a horsehair worm (nematomorph): a very long, wire-thin, stiff,
dark brown worm, shown as the writhing 'Gordian knot' tangle these worms form in water after
leaving their host, one end trailing free. The head end is slightly paler and rounded; the
cuticle is dark with faint ring texture. Swim style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/HorsehairWorm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BROWN = (0.30, 0.18, 0.08)
DARK = (0.16, 0.09, 0.04)
HEAD = (0.62, 0.50, 0.36)
R = 0.017


def path():
    ctrl = [Vector((0.0, -0.78, 0.05)), Vector((0.05, -0.62, 0.02)), Vector((-0.05, -0.50, 0.05))]
    # a knot: a torus-knot-like tangle around the centre
    for i in range(40):
        a = i / 39 * math.tau * 3.2
        r = 0.20 + 0.08 * math.cos(2.5 * a)
        ctrl.append(Vector((math.cos(a) * r, 0.05 + math.sin(a) * r, 0.09 * math.sin(2.5 * a) + 0.10)))
    ctrl += [Vector((0.25, 0.35, 0.1)), Vector((0.40, 0.55, 0.05)), Vector((0.42, 0.78, 0.02))]
    return ctrl


def build():
    mb = nh.MeshBuilder()

    def col(t, co, n, k):
        if t < 0.006:
            return HEAD
        return wm.annuli(nh.lerp(BROWN, DARK, 0.5 + 0.5 * noise.noise(co * 9)), k, 2, 0.85)
    wm.worm(mb, path(), lambda t: R * (0.85 if t < 0.004 else 1.0) * (1 - 0.4 * nh.smoothstep(0.97, 1.0, t)),
            col, rings=520, sides=6)
    return ec.centre(mb.to_object("HorsehairWorm", roughness=0.25))


if __name__ == "__main__":
    nh.run(build, "HorsehairWorm", background=(0.10, 0.16, 0.14), views=((35, 35), (0, 85)))
