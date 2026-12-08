"""
The devil's worm (Halicephalobus mephisto), a half-millimetre nematode from hot water in
fractures deep in South African gold mines: a short, stout, glassy-white worm with a
blunt head and a tapering tail, curled on a chip of quartz rock veined with gold and coated
with the orange-brown bacterial film it grazes. Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/DevilsWorm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WORM = (0.94, 0.92, 0.86)
GUT = (0.76, 0.66, 0.46)
ROCK = (0.78, 0.77, 0.74)
ROCK_D = (0.40, 0.38, 0.38)
GOLD = (0.95, 0.72, 0.20)
FILM = (0.72, 0.40, 0.16)


def build():
    mb = nh.MeshBuilder()
    rock = nh.ellipsoid((0, 0.05, -0.20), (0.75, 0.65, 0.22), subdivisions=3)
    off = Vector((3.1, 1.7, 0.2))
    for v in rock.verts:
        v.co += v.co.normalized() * 0.08 * noise.noise(v.co * 3 + off)
        if v.co.z > -0.1:
            v.co.z = -0.1 + (v.co.z + 0.1) * 0.5

    def rock_col(co, n):
        c = nh.lerp(ROCK, ROCK_D, 0.5 + 0.5 * noise.noise(co * 6 + off))
        if abs(noise.noise(co * 2.5 + Vector((7, 1, 3)))) < 0.025:
            c = GOLD
        if n.z > 0.5 and noise.noise(co * 4 + Vector((2, 9, 4))) > 0.25:
            c = nh.lerp(c, FILM, 0.6)
        return c
    mb.add(rock, rock_col, smooth=False)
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
