"""
Bootlace worm (Lineus longissimus), a ribbon worm (nemertean): an immensely long, soft,
slightly flattened, glossy chocolate-brown to blackish worm with fine paler lengthwise lines,
lying in the loose, tangled heap it forms under stones. The front end rises from the pile:
a slightly widened, spatulate head with a long groove (cephalic slit) on each side and the
pore of the proboscis at its tip. Swim style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/BootlaceWorm.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BROWN = (0.26, 0.14, 0.09)
DARK = (0.14, 0.07, 0.05)
LINE = (0.52, 0.36, 0.24)
HEAD = (0.34, 0.18, 0.12)
SLIT = (0.85, 0.80, 0.70)
R = 0.032


def path():
    """Head held up in front, then the body heaped in loose overlapping loops."""
    rng = random.Random(4)
    ctrl = [Vector((0, -0.95, 0.30)), Vector((0, -0.78, 0.22)), Vector((0.05, -0.58, 0.12))]
    for i in range(16):
        a = i * 1.9 + rng.uniform(-0.3, 0.3)
        rr = 0.32 + 0.22 * math.sin(i * 0.7)
        ctrl.append(Vector((math.cos(a) * rr, 0.05 + math.sin(a) * rr * 0.8, 0.03 + 0.03 * (i % 4))))
    return ctrl


def build():
    mb = nh.MeshBuilder()

    def col(t, co, n, k):
        c = nh.lerp(BROWN, DARK, 0.5 + 0.5 * noise.noise(co * 6))
        if t < 0.03:
            c = HEAD
        # fine pale lengthwise lines: a few angular bands of the section
        a = math.atan2(n.z, n.x) if abs(n.y) < 0.9 else 0
        if abs(math.sin(a * 3)) < 0.12 and n.z > -0.3:
            c = nh.lerp(c, LINE, 0.7)
        return c

    def rad(t):
        r = R * (1.0 if t > 0.015 else 0.6 + 0.4 * t / 0.015)
        if t < 0.03:
            r *= 1.25
        return r * (1 - 0.7 * nh.smoothstep(0.9, 1.0, t))
    pts, fr = wm.worm(mb, path(), rad, col, rings=460, sides=7)
    # cephalic slits along the head sides
    for s in (-1, 1):
        a, b = fr(0.003), fr(0.025)
        p0 = a[0] + a[2] * s * R * 1.1
        p1 = b[0] + b[2] * s * R * 1.1
        mb.add(nh.tube([p0, p1], [R * 0.18, R * 0.18], sides=4), SLIT, smooth=False)
    return ec.centre(mb.to_object("BootlaceWorm", roughness=0.15))


if __name__ == "__main__":
    ec.export(build, "BootlaceWorm")
