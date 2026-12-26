"""
Procedural Acanthaster planci (crown-of-thorns starfish, Indo-Pacific reefs, ~35 cm).

A big disc with 13-16 short, stout arms in a ring, every part of the upper surface covered in
long, sharp, venomous spines (purplish-grey bodies, red-tipped spines). It humps over live
coral, everts its stomach over it and digests the polyps; outbreaks strip reefs bare.
Faces -Y, pivot on the sea floor. Tube feet on the underside, visible at the arm edges.

Output: Assets/Resources/Models/Species/AcanthasterPlanci.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "AcanthasterPlanci"
BODY = (0.45, 0.32, 0.46)
BODY2 = (0.58, 0.30, 0.30)
S0 = (0.50, 0.46, 0.56)
S1 = (0.88, 0.22, 0.18)
FOOT = (0.88, 0.80, 0.70)
UNDER = (0.80, 0.62, 0.52)


def build():
    rng = random.Random(15)
    mb = nh.MeshBuilder()
    fused, lines = k.star_body(mb, 15, 1.0, 0.36, 0.115, 0.14, BODY, w_exp=0.5, n=10, lift=0.06)
    def col(co, n):
        c = nh.lerp(BODY, BODY2, 0.5 + 0.5 * noise.noise(co * 10))
        return UNDER if n.z < -0.3 else c
    mb.add(fused, col)
    # long sharp spines over disc and arms
    for a0, cen, rad in lines:
        side = Vector((-math.sin(a0), math.cos(a0), 0))
        for i in range(1, len(cen) - 1):
            for o in (-1, 0, 1):
                if rad[i] < 0.025 and o:
                    continue
                c = cen[i]
                b = c + side * rad[i] * 0.55 * o + Vector((0, 0, rad[i] * 0.75))
                d = Vector((0, 0, 1)) + side * o * 0.55 + Vector((math.cos(a0), math.sin(a0), 0)) * 0.25
                L = 0.17 * (0.6 + 0.4 * rad[i] / 0.115) * rng.uniform(0.85, 1.1)
                k.spine(mb, b, d, L, 0.013, S0, S1, sides=4, taper=0.1, mid=0.6)
    for d in k.fib_dirs(90, rng, zmin=0.3, jitter=0.1):
        base = Vector((d.x * 0.32, d.y * 0.32, 0.06 + d.z * 0.14))
        k.spine(mb, base, d, 0.19 * rng.uniform(0.8, 1.1), 0.013, S0, S1, sides=4, taper=0.1, mid=0.6)
    k.arm_feet(mb, lines, FOOT, per_arm=7, reach=0.05, r=0.01)
    return k.finish(mb, NAME, 0.6)

if __name__ == "__main__":
    k.run(build, NAME, views=((35, 35), (0, 85), (-90, 8)))
