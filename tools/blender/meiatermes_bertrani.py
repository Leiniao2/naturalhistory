"""
Procedural Meiatermes bertrani, a winged alate (the dispersing reproductive caste),
for map colonies.

One of the oldest termites known, from 125-million-year-old Early Cretaceous amber
and rock of northern Spain: a small, soft-bodied, pale tan termite only 6-8 mm long,
plainer and less specialised than later termites, with ordinary chewing mandibles
rather than a soldier's enlarged jaws, small compound eyes, short beaded antennae,
and two pairs of long, equal, membranous wings held flat over its back, which it
would have shed after a single dispersal flight to found a new colony - the way
winged termites still do today.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/meiatermes_bertrani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MeiatermesAlate.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

HEAD = (0.62, 0.46, 0.26)
JAW = (0.30, 0.20, 0.10)
CREAM = (0.86, 0.78, 0.60)
LEG = (0.78, 0.66, 0.46)
WING = (0.80, 0.76, 0.66)          # pale, clear membrane (nh_model.WING_ALPHA)
VEIN = (0.42, 0.34, 0.22)
BASE = 0.055
HIP = BASE + 0.018


def abdo_col(co, n):
    c = CREAM
    if (co.y * 20) % 1.0 < 0.14 and n.z > -0.2:
        c = ik.darker(c, 0.82)
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.45)
    return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def wing_col(u, v):
    return WING


def build():
    mb = nh.MeshBuilder()
    mb.add(ik.body([(0, -0.02, BASE + 0.052, 0.0, 0.0), (0, 0.0, BASE + 0.052, 0.060, 0.045),
                    (0, 0.10, BASE + 0.060, 0.082, 0.058), (0, 0.20, BASE + 0.056, 0.076, 0.053),
                    (0, 0.28, BASE + 0.045, 0.040, 0.032), (0, 0.31, BASE + 0.045, 0.0, 0.0)], sides=16, steps=6),
           abdo_col)
    for y, w in ((-0.12, 0.044), (-0.075, 0.042), (-0.03, 0.046)):
        mb.add(nh.uv_ellipsoid((0, y, BASE + 0.040), (w, 0.026, 0.028), 12, 6), ik.shade(LEG, 0.3))
    mb.add(ik.body([(0, -0.33, BASE + 0.050, 0.0, 0.0), (0, -0.32, BASE + 0.050, 0.052, 0.036),
                    (0, -0.285, BASE + 0.053, 0.062, 0.044), (0, -0.19, BASE + 0.053, 0.060, 0.044),
                    (0, -0.145, BASE + 0.048, 0.040, 0.034), (0, -0.125, BASE + 0.045, 0.0, 0.0)], sides=14, steps=4),
           ik.shade(HEAD, 0.45, power=12))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.045, -0.305, BASE + 0.054), (0.013, 0.013, 0.013), (0.06, 0.045, 0.03))
        pts = [Vector((s * 0.025, -0.325, BASE + 0.045)), Vector((s * 0.034, -0.365, BASE + 0.040)),
               Vector((s * 0.022, -0.40, BASE + 0.034)), Vector((-s * 0.006, -0.425, BASE + 0.028))]
        mb.add(nh.tube(pts, [0.014, 0.010, 0.006, 0.0], sides=7), ik.shade(JAW, 0.5, power=12))
        ik.antenna(mb, [(s * 0.05, -0.31, BASE + 0.06), (s * 0.09, -0.35, BASE + 0.075),
                        (s * 0.12, -0.39, BASE + 0.07)], 0.008, 0.006, LEG, segs=11)
    feet = hk.six_legs(mb, [
        ((0.045, -0.11), (0.11, -0.16, BASE + 0.038), (0.14, -0.23, 0.016), (0.15, -0.27), 0),
        ((0.045, -0.055), (0.12, -0.04, BASE + 0.038), (0.15, 0.0, 0.016), (0.165, 0.02), 1),
        ((0.045, -0.01), (0.115, 0.08, BASE + 0.038), (0.14, 0.16, 0.016), (0.15, 0.21), 2),
    ], HIP, LEG, radii=(0.012, 0.0095, 0.006, 0.0038), tarsi=3)
    # two pairs of long, equal, membranous wings held flat over the back
    for hinge_y, sweep, lift, span in ((-0.07, 6, 2, 0.46), (0.0, 10, 1, 0.44)):
        ik.place_wing(mb, lambda span=span: ik.wing(span, ik.ellipse_chord(0.072, offset=0.25, tip_round=0.3, root=0.35),
                                                     wing_col, nu=22, nv=6, thickness=0.0035, clear=True,
                                                     vein_col=VEIN, vein_w=0.0014, venation=dict(n_long=4, forks=0.3,
                                                     cross=0.05, open_cells=3.0, wobble=0.006, samples=28), seed=7),
                      hinge=(0.03, hinge_y, BASE + 0.062), sweep=sweep, lift=lift)
    return ik.ground_finish(mb, "MeiatermesAlate", HIP, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "MeiatermesAlate", **ik.GROUND_VIEWS)
