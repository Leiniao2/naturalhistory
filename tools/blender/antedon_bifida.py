"""
Procedural Antedon bifida (rosy feather star, North-East Atlantic, crown ~15 cm across).

A stalkless crinoid: a small round body (cup) with ten long feathery arms (five that fork at
the base) fringed with pinnules, fanned up and out to strain plankton; underneath a ring of
clawed cirri with which it grips seaweed and rock and can crawl or swim by waving its arms.
Rosy pink, banded. Pivot on the sea floor.

Output: Assets/Resources/Models/Species/AntedonBifida.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "AntedonBifida"
CUP = (0.78, 0.30, 0.34)
C0 = (0.82, 0.36, 0.42)
C1 = (0.98, 0.78, 0.80)
CIRRI = (0.90, 0.58, 0.56)


def build():
    rng = random.Random(3)
    mb = nh.MeshBuilder()
    mb.add(nh.ellipsoid((0, 0, 0.12), (0.075, 0.075, 0.05), subdivisions=3), CUP)
    # clawed cirri: curved legs holding the body above the rock
    for j in range(14):
        a = j / 14 * math.tau + rng.uniform(-0.1, 0.1)
        o = Vector((math.cos(a), math.sin(a), 0))
        p0 = o * 0.05 + Vector((0, 0, 0.10))
        p1 = o * 0.13 + Vector((0, 0, 0.08))
        p2 = o * 0.17 + Vector((0, 0, 0.0))
        p3 = o * 0.15 + Vector((0, 0, -0.01))
        mb.add(nh.tube([p0, p1, p2, p3], [0.009, 0.0075, 0.006, 0.002], sides=4), CIRRI, smooth=False)
    k.crown(mb, rng, Vector((0, 0, 0.15)), (0, 0, 1), 5, 0.40, C0, C1, 0.075, forks=1, spread=1.1, curl=0.5, r=0.010, n=16)
    return k.finish(mb, NAME, 0.6)

if __name__ == "__main__":
    k.run(build, NAME, bg=(0.03, 0.08, 0.12), views=((35, 28), (0, 80), (-90, 8)))
