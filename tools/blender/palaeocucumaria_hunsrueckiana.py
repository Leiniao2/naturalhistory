"""
Procedural Palaeocucumaria hunsrueckiana (Early Devonian stem-group sea cucumber, Hunsruck
Slate of Germany, a few centimetres long).

An early relative of sea cucumbers, preserved in pyrite: a small spindle-shaped body covered
in a mosaic of small calcite plates (greyish, with a golden pyrite sheen), five radial rows of
larger plates with tube feet along its length, and at the front a ring of long, tentacle-like
feeding tube feet round the mouth. Faces -Y, pivot on the sea floor.

Output: Assets/Resources/Models/Species/Palaeocucumaria.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "Palaeocucumaria"
PLATE = (0.46, 0.44, 0.40)
PLATE2 = (0.70, 0.60, 0.30)
RAD = (0.72, 0.64, 0.34)
FOOT = (0.62, 0.54, 0.28)
TENT = (0.78, 0.68, 0.36)


def build():
    rng = random.Random(13)
    mb = nh.MeshBuilder()
    L, R = 1.0, 0.17
    n = 22
    pts, rad = [], []
    for i in range(n):
        u = i / (n - 1)
        pts.append(Vector((0, (u - 0.5) * L, R * 0.9)))
        rad.append(R * (1.0 - abs(2 * u - 1) ** 2.4) ** 0.5)
    rad[0] = rad[-1] = 0.0
    def col(co, nn):
        c = noise.cell(co * 38.0)    # plate mosaic: dark seams, lighter plate centres
        t = min(1.0, c * 2.2)
        base = nh.lerp(PLATE2, PLATE, 0.5 + 0.5 * noise.noise(co * 9))
        return nh.lerp(base, (0.22, 0.20, 0.18), 0.65 * (1 - t) ** 2)
    mb.add(nh.tube(pts, rad, sides=20, scale_xy=(1.0, 0.8)), col)
    # five radial rows of larger plates + tube feet along the body
    for kk in range(5):
        a = kk / 5 * math.tau + math.pi  # one row on the underside
        for i in range(2, n - 2):
            p, r = pts[i], rad[i]
            d = Vector((math.sin(a), 0, -math.cos(a)))
            b = p + Vector((d.x * r, 0, d.z * r * 0.8))
            mb.add(nh.ellipsoid(tuple(b), (0.034, 0.030, 0.014), subdivisions=1, rotation=None), RAD)
            if i % 2 == 0:
                k.tube_foot(mb, b, d, 0.04, 0.008, FOOT)
    # ring of long tentacle-like tube feet round the mouth
    f = pts[0] + Vector((0, 0.01, 0))
    for j in range(15):
        a = j / 15 * math.tau
        d = Vector((math.cos(a) * 0.7, -1.0, math.sin(a) * 0.7 + 0.1))
        b = f + Vector((math.cos(a), 0, math.sin(a))) * 0.05
        k.spine(mb, b, d, 0.25, 0.017, TENT, FOOT, sides=5, taper=0.5)
    return k.finish(mb, NAME, 0.4)

if __name__ == "__main__":
    k.run(build, NAME, views=((40, 25), (-90, 8), (0, 12)))
