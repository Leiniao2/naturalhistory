"""
Procedural Pisaster ochraceus (ochre sea star, Pacific rocky shores of North America, ~25-35 cm).

A stout, heavy five-armed star with a broad central disc and thick tapering arms, purple
(or orange-yellow) on top and studded with small white spines arranged in a net-like
pattern; strong rows of tube feet underneath let it grip wave-washed rock and pull open
mussels. The classic 'keystone predator'. Faces -Y, pivot on the sea floor.

Output: Assets/Resources/Models/Species/PisasterOchraceus.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "PisasterOchraceus"
PURPLE = (0.38, 0.14, 0.40)
PURPLE2 = (0.55, 0.22, 0.50)
SPINE = (0.96, 0.93, 0.88)
FOOT = (0.90, 0.74, 0.60)
UNDER = (0.85, 0.65, 0.55)


def build():
    rng = random.Random(8)
    mb = nh.MeshBuilder()
    fused, lines = k.star_body(mb, 5, 1.0, 0.27, 0.21, 0.17, PURPLE, w_exp=0.6)
    def col(co, n):
        c = nh.lerp(PURPLE, PURPLE2, 0.5 + 0.5 * noise.noise(co * 14))
        return UNDER if n.z < -0.3 else c
    mb.add(fused, col)
    # white spines on the surface: mid-line row, two side rows and the disc ring (reticulate look)
    for a0, cen, rad in lines:
        side = Vector((-math.sin(a0), math.cos(a0), 0))
        for i in range(2, len(cen) - 2):
            for o in (-1, 0, 1):
                if (i + o) % 2:
                    continue
                c = cen[i]
                b = c + side * rad[i] * 0.7 * o + Vector((0, 0, rad[i] * 0.85 - 0.01 * abs(o)))
                k.spine(mb, b, Vector((0, 0, 1)) + side * o * 0.5, 0.045, 0.012, SPINE, SPINE, sides=4, taper=0.5)
    for d in k.fib_dirs(60, rng, zmin=0.55):
        r = 0.27 * 0.95
        k.spine(mb, Vector((d.x * r, d.y * r, 0.04 + d.z * 0.17)), d, 0.05, 0.012, SPINE, SPINE, sides=4, taper=0.5)
    k.arm_feet(mb, lines, FOOT, per_arm=14, reach=0.05, r=0.012)
    return k.finish(mb, NAME, 0.7)

if __name__ == "__main__":
    k.run(build, NAME, views=((35, 35), (0, 85), (-90, 8)))
