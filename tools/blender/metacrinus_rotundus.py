"""
Procedural Metacrinus rotundus (Japanese sea lily, stalked crinoid of the western Pacific
slopes, up to ~60 cm tall).

A stalked crinoid with a short, stout five-sided stalk covered with dense whorls of curved
cirri that anchor it to the rock, topped by a crown of ten feathery arms (five that fork once)
spread into a fan facing the current; each arm is lined with pinnules. Yellow-brown with pale
arm tips. Pivot on the sea floor.

Output: Assets/Resources/Models/Species/MetacrinusRotundus.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "MetacrinusRotundus"
STALK = (0.66, 0.50, 0.26)
C0 = (0.74, 0.58, 0.18)
C1 = (0.96, 0.88, 0.55)


def build():
    rng = random.Random(14)
    mb = nh.MeshBuilder()
    H = 0.50
    pts = []
    for i in range(18):
        t = i / 17
        pts.append(Vector((0.10 * math.sin(t * 2.0), 0.0, t * H)))
    mb.add(nh.ellipsoid((0, 0, 0.012), (0.08, 0.08, 0.025), subdivisions=2), STALK)
    k.stalk(mb, pts, 0.020, STALK, cirri_every=2, cirri_len=0.13, cirri_n=5, rng=rng)
    top = pts[-1]
    mb.add(nh.ellipsoid(tuple(top + Vector((0, 0, 0.02))), (0.04, 0.04, 0.04), subdivisions=2), STALK)
    # crown tilted toward the current: fan of 10 arms
    k.crown(mb, rng, top + Vector((0, 0, 0.04)), (0.25, -0.2, 1.0), 5, 0.26, C0, C1, 0.06, forks=1, spread=1.0, curl=0.5, r=0.013, n=14)
    return k.finish(mb, NAME, 0.6, center_xy=False)

if __name__ == "__main__":
    k.run(build, NAME, bg=(0.03, 0.08, 0.12), views=((35, 18), (0, 75), (-90, 5)))
