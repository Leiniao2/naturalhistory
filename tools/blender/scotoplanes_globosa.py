"""
Procedural Scotoplanes globosa (sea pig, deep-sea floor, ~10 cm).

A plump, translucent pink-violet sea cucumber that walks across the abyssal mud on a row of
big, stiff, conical tube feet like legs (about seven pairs, they also act as stilts), with a
few soft pointed papillae on its back and a rosette of short feeding tentacles round the mouth
at the front. Swallows the mud for its organic bits and travels in herds. Faces -Y.

Output: Assets/Resources/Models/Species/ScotoplanesGlobosa.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "ScotoplanesGlobosa"
SKIN = (0.88, 0.58, 0.66)
SKIN2 = (0.72, 0.40, 0.56)
LEG = (0.80, 0.50, 0.60)
LEG_T = (0.96, 0.76, 0.82)
TENT = (0.92, 0.70, 0.76)


def build():
    rng = random.Random(10)
    mb = nh.MeshBuilder()
    L, W, H = 0.80, 0.24, 0.20
    zc = 0.17
    def deform(v):
        return 1.0
    def col(co, n):
        return nh.lerp(SKIN, SKIN2, 0.5 + 0.5 * noise.noise(co * 10))
    mb.add(nh.ellipsoid((0, 0, zc), (W, L / 2, H), subdivisions=4), col)
    # seven pairs of conical walking legs (large tube feet) along the sides
    for i in range(7):
        y = -0.28 + i * 0.095
        s = math.sqrt(max(0.0, 1 - (y / (L / 2)) ** 2))
        for sg in (-1, 1):
            x = sg * W * s * 0.85
            base = Vector((x, y, zc - 0.03))
            tip = Vector((x + sg * 0.07, y, 0.0))
            mid = base.lerp(tip, 0.5)
            mb.add(nh.tube([base + Vector((0, 0, 0.05)), mid, tip], [0.040, 0.030, 0.012], sides=7), LEG, smooth=False)
            mb.add(nh.ellipsoid(tuple(tip + Vector((0, 0, 0.004))), (0.016, 0.016, 0.008), subdivisions=1), LEG_T)
    # soft dorsal papillae: three pointed ones toward the back
    for y in (0.10, 0.22, 0.32):
        s = math.sqrt(max(0.0, 1 - (y / (L / 2)) ** 2))
        for sg in (-1, 1):
            b = Vector((sg * W * s * 0.4, y, zc + H * s * 0.95))
            k.spine(mb, b, Vector((sg * 0.25, 0.3, 1)), 0.10, 0.020, SKIN2, LEG_T, sides=6, taper=0.2)
    # mouth rosette of short tentacles at the front
    f = Vector((0, -L / 2 + 0.02, zc - 0.01))
    for j in range(10):
        a = j / 10 * math.tau
        d = Vector((math.cos(a) * 0.5, -1.0, math.sin(a) * 0.5 - 0.1))
        b = f + Vector((math.cos(a), 0, math.sin(a))) * 0.05
        k.spine(mb, b, d, 0.09, 0.016, TENT, TENT, sides=5, taper=0.7)
        mb.add(nh.ellipsoid(tuple(b + d.normalized() * 0.09), (0.020, 0.020, 0.014), subdivisions=1), LEG_T)
    return k.finish(mb, NAME, 0.5)

if __name__ == "__main__":
    k.run(build, NAME, bg=(0.02, 0.04, 0.08), ground=(0.28, 0.25, 0.24), views=((40, 25), (-90, 8), (0, 12)))
