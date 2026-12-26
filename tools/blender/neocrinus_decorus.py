"""
Procedural Neocrinus decorus (Caribbean sea lily, stalked crinoid of deep slopes, ~1 m tall).

A living stalked crinoid: a slender five-sided stalk, built of stacked discs, rising from a
holdfast on the rock; at the top a cup carrying five arms that fork again and again, every arm
fringed on both sides with pinnules like a feather, held open in a bowl to filter the current.
The stalk has whorls of short cirri at intervals. Pale orange-cream. Pivot on the sea floor.

Output: Assets/Resources/Models/Species/NeocrinusDecorus.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "NeocrinusDecorus"
STALK = (0.80, 0.62, 0.42)
C0 = (0.84, 0.50, 0.28)
C1 = (0.97, 0.80, 0.56)


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    H = 0.95
    pts = []
    for i in range(24):
        t = i / 23
        pts.append(Vector((0.05 * math.sin(t * 2.3), 0.04 * math.sin(t * 3.1), t * H)))
    mb.add(nh.ellipsoid((0, 0, 0.012), (0.07, 0.07, 0.025), subdivisions=2), STALK)  # holdfast
    k.stalk(mb, pts, 0.014, STALK, cirri_every=3, cirri_len=0.10, cirri_n=5, rng=rng)
    top = pts[-1]
    mb.add(nh.ellipsoid(tuple(top + Vector((0, 0, 0.012))), (0.032, 0.032, 0.03), subdivisions=2), STALK)
    k.crown(mb, rng, top + Vector((0, 0, 0.03)), (0, 0, 1), 5, 0.27, C0, C1, 0.055, forks=2, spread=0.85, curl=0.7, r=0.011, n=14)
    return k.finish(mb, NAME, 0.6, center_xy=False)

if __name__ == "__main__":
    k.run(build, NAME, bg=(0.03, 0.08, 0.12), views=((35, 18), (0, 75), (-90, 5)))
