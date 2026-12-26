"""
Procedural Dendraster excentricus (eccentric sand dollar, Pacific coast of North America, ~8 cm).

A flat, round, plate-like test about 8 cm across: the five-petal flower pattern on top (the
five rows of tube-foot pores) is clearly off-centre toward the back, the edge has a thin rim,
the test is velvety with a coat of tiny spines, and the mouth sits on the underside. Purple-
brown. Faces -Y (the mouth side/front edge), pivot on the sand.

Output: Assets/Resources/Models/Species/DendrasterExcentricus.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "DendrasterExcentricus"
R, T = 0.40, 0.045
BASE = (0.36, 0.24, 0.34)
PETAL = (0.20, 0.12, 0.20)
LIGHT = (0.52, 0.38, 0.48)
OFFY = 0.07   # apical system sits toward the back (+y)


def build():
    rng = random.Random(3)
    mb = nh.MeshBuilder()
    def tcol(co, n):
        return nh.lerp(BASE, LIGHT, 0.3 * noise.noise(co * 25) + 0.2)
    # flattened dome with a thin sharp edge
    mb.add(nh.ellipsoid((0, 0, T), (R, R * 0.97, T), subdivisions=4,
                        deform=lambda v: 1.0 + 0.0 * v.z), tcol)
    # tiny velvet spines on top and bottom
    for d in k.fib_dirs(1100, rng, zmin=-1, jitter=0.01):
        if abs(d.z) < 0.35:
            continue
        base = Vector((d.x * R * 0.99, d.y * R * 0.96, d.z * T + T))
        k.spine(mb, base, Vector((d.x * 0.2, d.y * 0.2, d.z)), 0.022, 0.0035, BASE, LIGHT, sides=3, taper=0.3)
    # five petals radiating from the off-centre apex (rows of tube-foot pores)
    def zs(x, y):
        return T + T * math.sqrt(max(0.0, 1 - (x / R) ** 2 - (y / (R * 0.97)) ** 2))
    for j in range(5):
        a = -math.pi / 2 + j / 5 * math.tau
        pts = []
        for i in range(9):
            t = i / 8
            r = 0.03 + 0.24 * t
            x, y = math.cos(a) * r, OFFY + math.sin(a) * r
            pts.append(Vector((x, y, zs(x, y) + 0.004)))
        w = [0.006, 0.020, 0.030, 0.034, 0.034, 0.030, 0.024, 0.014, 0.0]
        mb.add(nh.tube(pts, w, sides=8, scale_xy=(1.0, 0.25)), PETAL, smooth=False)
        for sx in (-1, 1):  # light pore lines either side of the petal
            pass
    mb.add(nh.ellipsoid((0, OFFY, zs(0, OFFY) + 0.004), (0.028, 0.028, 0.01), subdivisions=1), LIGHT)
    # mouth underneath
    mb.add(nh.ellipsoid((0, 0, 0.0), (0.03, 0.03, 0.015), subdivisions=1), (0.12, 0.07, 0.10))
    obj = k.finish(mb, NAME, 0.8, center_xy=False)
    return obj

if __name__ == "__main__":
    k.run(build, NAME, views=((35, 40), (0, 85), (-90, 8)))
