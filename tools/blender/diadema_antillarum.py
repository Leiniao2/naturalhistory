"""
Procedural Diadema antillarum (long-spined / black sea urchin, Caribbean reefs, ~10 cm test).

A small, thin, fragile black test bristling with needle-like spines up to 3x its diameter,
the longest on top and sideways, arranged in the five-fold pattern of the animal; a ring of
iridescent blue dots around the anal cone on top, and a few tube feet visible near the base.
Faces -Y, pivot on the sea floor.

  blender --background --python tools/blender/diadema_antillarum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DiademaAntillarum.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "DiademaAntillarum"
R, FLAT, ZC = 0.20, 0.72, 0.0
TEST = (0.06, 0.05, 0.08)
SPINE0 = (0.04, 0.03, 0.04)
SPINE1 = (0.20, 0.17, 0.16)
BAND = (0.55, 0.30, 0.10)
BLUE = (0.10, 0.45, 0.95)
FOOT = (0.30, 0.25, 0.25)


def build():
    rng = random.Random(4)
    mb = nh.MeshBuilder()
    def tcol(co, n):
        phi = math.atan2(co.y, co.x)
        a = k.penta(phi)
        c = nh.lerp(TEST, (0.14, 0.11, 0.14), 1 - a)  # paler ambulacral bands
        if n.z > 0.93:
            c = nh.lerp(c, BAND, 0.8)
        return c
    k.urchin_test(mb, R, FLAT, ZC, tcol, 0.02)
    # blue iridescent dots round the top (anal area)
    for i in range(10):
        a = i / 10 * math.tau
        p = Vector((math.cos(a) * R * 0.33, math.sin(a) * R * 0.33, R * FLAT * 0.92))
        mb.add(nh.ellipsoid(tuple(p), (0.011, 0.011, 0.006), subdivisions=1), BLUE)
    mb.add(nh.ellipsoid((0, 0, R * FLAT * 0.99), (0.025, 0.025, 0.014), subdivisions=1), BAND)
    # spines
    for d in k.fib_dirs(220, rng, zmin=-0.45, jitter=0.07):
        base = k.urchin_pt(d, R, FLAT, ZC)
        phi = math.atan2(d.y, d.x)
        long_ = rng.random() < 0.45 and d.z > -0.1
        L = (0.62 if long_ else 0.30) * rng.uniform(0.75, 1.1) * (1 - 0.3 * max(0.0, -d.z))
        tilt = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.14
        out = (d + tilt + Vector((0, 0, -0.18 if d.z < 0.2 else 0.0))).normalized()
        k.spine(mb, base - d * 0.01, out, L, 0.0085, SPINE0, SPINE1, sides=4, taper=0.1, mid=0.6)
    k.ambulacral_feet(mb, R, FLAT, ZC, FOOT, per_col=5, reach=0.04, r=0.005, zmin=-0.25)
    return k.finish(mb, NAME, 0.45)

if __name__ == "__main__":
    k.run(build, NAME)
