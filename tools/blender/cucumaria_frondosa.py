"""
Procedural Cucumaria frondosa (orange-footed sea cucumber, North Atlantic, up to ~50 cm).

A thick, leathery, dark-brown cylinder, rounded at both ends and slightly arched, with the
tube feet in five straight rows running the whole length of its body (cream-orange suckers,
five-fold symmetry), and at the front a bushy crown of ten large, branching, feathery tentacles
it spreads into the current and licks clean one by one. Faces -Y, pivot on the sea floor.

Output: Assets/Resources/Models/Species/CucumariaFrondosa.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "CucumariaFrondosa"
SKIN = (0.30, 0.17, 0.10)
SKIN2 = (0.46, 0.27, 0.15)
SOLE = (0.62, 0.40, 0.25)
FOOT = (0.95, 0.62, 0.30)
TENT0 = (0.72, 0.40, 0.18)
TENT1 = (0.95, 0.70, 0.40)
L, R = 1.30, 0.17


def build():
    rng = random.Random(5)
    mb = nh.MeshBuilder()
    def prof(u):
        return (1.0 - abs(2 * u - 1) ** 3.2) ** 0.45
    def col(co, n):
        return nh.lerp(SKIN, SKIN2, 0.5 + 0.5 * noise.noise(co * 12)) if n.z > -0.4 else SOLE
    n = 26
    pts, rad = [], []
    for i in range(n):
        u = i / (n - 1)
        pts.append(Vector((0, (u - 0.5) * L, R * 0.85 + 0.06 * math.sin(u * math.pi))))
        rad.append(R * prof(u) * (1 + 0.05 * math.sin(u * 5)))
    rad[0] = rad[-1] = 0.0
    mb.add(nh.tube(pts, rad, sides=20, scale_xy=(1.0, 0.85)), col)
    # five rows of tube feet along the body: bottom, +-72, +-144 deg from the bottom
    for ang in (0, 72, -72, 144, -144):
        a = math.radians(ang)
        for i in range(2, n - 2):
            if i % 1:
                continue
            p, r = pts[i], rad[i]
            d = Vector((math.sin(a), 0, -math.cos(a)))
            if ang in (144, -144) and abs(i - n / 2) < 0:
                pass
            b = p + Vector((d.x * r, 0, d.z * r * 0.85)) * 0.97
            k.tube_foot(mb, b, d + Vector((0, 0.1 * (-1 if i % 2 else 1), 0)), 0.045, 0.012, FOOT)
    # crown of 10 branched tentacles at the front, held forward and up
    front = pts[0] + Vector((0, 0.01, 0.0))
    for j in range(10):
        a = j / 10 * math.tau
        d = Vector((math.cos(a) * 0.55, -1.0, math.sin(a) * 0.55 + 0.35))
        k.branched(mb, front + Vector((math.cos(a), 0, math.sin(a))) * 0.06, d, 0.16, 0.018, TENT0, TENT1, 3, rng, spread=0.9, curl=0.4)
    return k.finish(mb, NAME, 0.65)

if __name__ == "__main__":
    k.run(build, NAME, views=((40, 25), (-90, 8), (0, 10)))
