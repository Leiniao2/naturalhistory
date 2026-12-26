"""
Procedural Enypniastes eximia (swimming sea cucumber, 'Spanish dancer' of the deep, ~15 cm).

A translucent, pinkish-orange sea cucumber of the deep sea floor that can swim: the front of its
body carries a broad, ruffled veil (a skirt of webbed papillae) which it pumps like a jellyfish
bell to lift off the bottom and drift on the current; mouth tentacles dangle in a short
cluster below the front; the pointed tail end trails behind. Faces -Y, pivot at body centre.
Swim style.

Output: Assets/Resources/Models/Species/EnypniastesEximia.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "EnypniastesEximia"
BODY = (0.92, 0.50, 0.46)
BODY2 = (0.80, 0.34, 0.40)
VEIL0 = (0.95, 0.60, 0.52)
VEIL1 = (0.99, 0.84, 0.76)
TENT = (0.98, 0.72, 0.60)


def build():
    rng = random.Random(1)
    mb = nh.MeshBuilder()
    def col(co, n):
        return nh.lerp(BODY, BODY2, 0.5 + 0.5 * noise.noise(co * 9))
    pts, rad = [], []
    N = 18
    L = 0.9
    for i in range(N):
        u = i / (N - 1)
        pts.append(Vector((0, (u - 0.5) * L, 0.02 * math.sin(u * 3))))
        r = 0.19 * math.sin(math.pi * min(1.0, u * 1.05) ** 0.75) ** 0.6 * (1 - 0.5 * u)
        rad.append(max(r, 0.0))
    rad[0] = 0.0
    rad[-1] = 0.012
    mb.add(nh.tube(pts, rad, sides=16, scale_xy=(1.0, 0.8)), col)
    # veil: a ruffled skirt of webbed papillae round the front of the body, flaring forward like a bell
    front = pts[5]
    for j in range(64):
        a = j / 64 * math.tau
        o = Vector((math.cos(a), 0, math.sin(a)))
        b = front + o * 0.13 + Vector((0, 0.02, 0))
        wave = 1 + 0.2 * math.sin(a * 7)
        tip = b + (o * 0.8 + Vector((0, -0.6, 0))).normalized() * 0.22 * wave
        mid = b.lerp(tip, 0.5)
        mb.add(nh.tube([b, mid, tip], [0.030, 0.034, 0.012], sides=4, scale_xy=(1.0, 0.5)),
               lambda co, n, b=b: nh.lerp(VEIL0, VEIL1, min(1, (co - b).length / 0.22)), smooth=False)
    # mouth tentacles cluster at the very front, dangling
    f = pts[0] + Vector((0, 0.0, -0.02))
    for j in range(10):
        a = j / 10 * math.tau
        d = Vector((math.cos(a) * 0.4, -0.7, math.sin(a) * 0.4 - 0.4))
        b = f + Vector((math.cos(a), 0, math.sin(a))) * 0.04
        k.spine(mb, b, d, 0.12, 0.014, TENT, VEIL1, sides=5, taper=0.5)
    obj = k.finish(mb, NAME, 0.45, ground=False)
    return obj

if __name__ == "__main__":
    k.run(build, NAME, bg=(0.01, 0.03, 0.07), ground=None, views=((40, 20), (-90, 5), (0, 8)))
