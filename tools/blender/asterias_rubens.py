"""
Procedural Asterias rubens (common starfish, North-East Atlantic, up to ~30 cm across).

Five tapering, rounded arms of equal length round a small central disc, orange-brown on
top with a line of small pale spines down each arm and a pale madreporite on the disc;
along each arm's underside run grooves lined with rows of tube feet. Faces -Y, pivot on
the sea floor.

Output: Assets/Resources/Models/Species/AsteriasRubens.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector, noise  # noqa

NAME = "AsteriasRubens"
BODY = (0.80, 0.42, 0.20)
BODY2 = (0.62, 0.28, 0.14)
SPINE = (0.95, 0.88, 0.72)
FOOT = (0.92, 0.78, 0.52)
UNDER = (0.90, 0.78, 0.55)


def build():
    rng = random.Random(2)
    mb = nh.MeshBuilder()
    fused, lines = k.star_body(mb, 5, 1.0, 0.17, 0.15, 0.14, BODY, bend=0.0, w_exp=0.8)
    def col(co, n):
        c = nh.lerp(BODY, BODY2, 0.5 + 0.5 * noise.noise(co * 18))
        if n.z < -0.3:
            c = UNDER
        return c
    mb.add(fused, col)
    k.arm_spines(mb, lines, rng, 12, SPINE, SPINE, length=0.028, r=0.008, skip=0.05)
    mb.add(nh.ellipsoid((0.04, 0.04, 0.1), (0.028, 0.028, 0.008), subdivisions=1), SPINE)  # madreporite
    k.arm_feet(mb, lines, FOOT, per_arm=16, reach=0.045, r=0.007)
    return k.finish(mb, NAME, 0.65)

if __name__ == "__main__":
    k.run(build, NAME, views=((35, 35), (0, 85), (-90, 8)))
