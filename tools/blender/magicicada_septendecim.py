"""
Procedural Magicicada septendecim (17-year periodical cicada, eastern North America) in
flight, for map swarms.

A stout cicada about 3-4 cm long: a black body and a broad, blunt head with widely set,
bulging bright red eyes and three tiny ocelli; clear glassy wings longer than the body with
bright orange veins and leading edges, the forewing tip marked with a small dark "W";
orange legs. Males sing with drum-like tymbals at the base of the abdomen.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/magicicada_septendecim.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PeriodicalCicada.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BLACK = (0.04, 0.035, 0.03)
RED = (0.85, 0.10, 0.04)
ORANGE = (0.95, 0.48, 0.08)
MEMBRANE = (0.78, 0.80, 0.77)


def costa(u, v):
    return v < 0.13  # on the membrane grid's faces and corners (nv=8)


def fore_col(u, v):
    if costa(u, v):
        return ORANGE                               # orange costal edge (opaque)
    return MEMBRANE


# glassy see-through membranes (nh_model.WING_ALPHA) with the cicada's few bright orange veins:
# the long veins forking into the row of cells round the tip, a few crossveins
FORE_VEINS = dict(preset="sparse", n_long=6, forks=0.6, cross=0.13, samples=40)
HIND_VEINS = dict(preset="sparse", n_long=5, forks=0.4, cross=0.16, samples=32)


def build():
    mb = nh.MeshBuilder()
    blk = ik.shade(BLACK, gloss=0.55, under=0.3, power=10)
    mb.add(ik.body([(0, -0.33, 0.0, 0.0, 0.0), (0, -0.32, 0.0, 0.08, 0.05), (0, -0.27, 0.01, 0.13, 0.07),
                    (0, -0.20, 0.02, 0.14, 0.10), (0, -0.05, 0.02, 0.13, 0.11), (0, 0.10, 0.0, 0.11, 0.09),
                    (0, 0.24, -0.02, 0.07, 0.06), (0, 0.31, -0.03, 0.02, 0.02), (0, 0.32, -0.03, 0.0, 0.0)],
                   sides=18, power=2.0),
           lambda co, n: nh.lerp(blk(co, n), ORANGE, 0.6) if co.y > 0.02 and (co.y * 22) % 1.0 < 0.12 and n.z < 0 else blk(co, n))
    mb.add(nh.uv_ellipsoid((0, -0.29, 0.02), (0.125, 0.05, 0.075), 16, 10), blk)          # broad short head
    mb.add(nh.uv_ellipsoid((0, -0.33, -0.01), (0.05, 0.03, 0.06), 10, 8), blk)            # ridged clypeus
    for k in range(4):
        mb.add(nh.tube([(-0.04, -0.355, 0.02 - k * 0.018), (0.04, -0.355, 0.02 - k * 0.018)], [0.004, 0.004], sides=4), (0.2, 0.1, 0.05))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.135, -0.27, 0.025), (0.04, 0.04, 0.04), RED, (1.0, 0.6, 0.5))
        ik.antenna(mb, [(s * 0.05, -0.33, 0.02), (s * 0.08, -0.36, 0.03)], 0.006, 0.003, BLACK, segs=4)
        for y, d in ((-0.22, -0.05), (-0.14, 0.02), (-0.06, 0.08)):
            h = Vector((s * 0.05, y, -0.06))
            k = h + Vector((s * 0.06, d, -0.03))
            a = k + Vector((s * 0.01, 0.05, -0.04))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.03, -0.01))], [0.011, 0.01, 0.007, 0.004], ORANGE, tarsi=2, claw=False)
    for x, y in ((0, -0.26), (-0.02, -0.24), (0.02, -0.24)):
        mb.add(nh.uv_ellipsoid((x, y + 0.01, 0.095), (0.008, 0.008, 0.006), 6, 4), RED)
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.22, offset=0.2, tip_round=0.35, root=0.3, skew=0.25), fore_col,
                                      nu=14, nv=8, vein_col=ORANGE, vein_w=0.0024, clear=True, solid=costa,
                                      venation=FORE_VEINS, seed=41),
                  hinge=(0.09, -0.16, 0.08), sweep=8, lift=10)
    ik.place_wing(mb, lambda: ik.wing(0.40, ik.ellipse_chord(0.18, offset=0.2, tip_round=0.4, root=0.4, skew=0.2), MEMBRANE,
                                      nu=10, nv=5, vein_col=ORANGE, vein_w=0.0022, clear=True,
                                      venation=HIND_VEINS, seed=42),
                  hinge=(0.08, -0.06, 0.06), sweep=25, lift=6)
    # the dark "W" near the forewing tips, as small dark marks on both wings
    return ik.flier_finish(mb, "PeriodicalCicada", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "PeriodicalCicada", **ik.FLIER_VIEWS)
