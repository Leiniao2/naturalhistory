"""
Procedural Pteronarcys californica (giant salmonfly, a stonefly) in flight, for map swarms.

A big stonefly up to 5 cm long: a long, soft, dark brown-black body with an orange-red collar
(pronotum) and orange seams between the segments, long thread antennae, two short cerci, and
two pairs of long smoky-grey wings with a dense net of dark veins; the broad hind wings fold
under the narrower forewings at rest. A heavy, clumsy flier, legs hanging down.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/pteronarcys_californica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Salmonfly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

DARK = (0.10, 0.07, 0.05)
ORANGE = (0.85, 0.35, 0.10)
WING = (0.46, 0.44, 0.40)        # smoky grey, see-through (nh_model.WING_ALPHA)
VEIN = (0.10, 0.08, 0.06)
LEG = (0.16, 0.11, 0.07)


def wing_col(u, v):
    return nh.lerp(WING, (0.55, 0.52, 0.47), v * 0.6)


# a dense net of dark veins: long veins forking toward the margin, many uneven crossveins
FORE_VEINS = dict(preset="net", n_long=7, samples=48, max_cross=600)
HIND_VEINS = dict(preset="net", n_long=10, samples=48, max_cross=600)  # the broad fan behind


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(DARK, ORANGE, -0.06, 0.42, 9, edge_frac=0.15, gloss=0.4)
    mb.add(ik.body([(0, -0.38, 0.0, 0.0, 0.0), (0, -0.37, 0.0, 0.045, 0.04), (0, -0.32, 0.005, 0.055, 0.045),
                    (0, -0.22, 0.01, 0.065, 0.06), (0, -0.06, 0.005, 0.06, 0.055), (0, 0.15, -0.005, 0.05, 0.045),
                    (0, 0.36, -0.015, 0.035, 0.032), (0, 0.42, -0.02, 0.02, 0.02), (0, 0.44, -0.02, 0.0, 0.0)],
                   sides=14, steps=8), col)
    # orange-red collar (pronotum)
    mb.add(nh.uv_ellipsoid((0, -0.27, 0.035), (0.068, 0.05, 0.03), 14, 8), ik.shade(ORANGE, 0.4))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.045, -0.35, 0.02), (0.018, 0.02, 0.02), (0.06, 0.05, 0.04))
        ik.antenna(mb, [(s * 0.02, -0.38, 0.02), (s * 0.07, -0.48, 0.05), (s * 0.14, -0.58, 0.05)], 0.006, 0.003, LEG, segs=16)
        hk.filament(mb, [(s * 0.01, 0.43, -0.02), (s * 0.04, 0.50, -0.01), (s * 0.06, 0.54, -0.01)], 0.006, 0.003, LEG, segs=6)
        for y, d in ((-0.25, -0.06), (-0.15, 0.0), (-0.05, 0.06)):
            h = Vector((s * 0.04, y, -0.04))
            k = h + Vector((s * 0.08, d, -0.04))
            a = k + Vector((s * 0.02, d * 0.6 + 0.04, -0.08))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.04, -0.02))], [0.012, 0.01, 0.007, 0.004], LEG, tarsi=3, claw=False)
    # hind wings: broad; forewings: long, narrower, ahead
    ik.place_wing(mb, lambda: ik.wing(0.58, ik.ellipse_chord(0.26, offset=0.2, tip_round=0.3, root=0.5, skew=0.05),
                                      wing_col, nu=14, nv=6, vein_col=VEIN, vein_w=0.0019, clear=True,
                                      venation=HIND_VEINS, seed=82),
                  hinge=(0.05, -0.10, 0.04), sweep=10, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.16, offset=0.3, tip_round=0.25, root=0.55),
                                      wing_col, nu=14, nv=5, vein_col=VEIN, vein_w=0.0019, clear=True,
                                      venation=FORE_VEINS, seed=81),
                  hinge=(0.05, -0.20, 0.05), sweep=-8, lift=9)
    return ik.flier_finish(mb, "Salmonfly", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "Salmonfly", **ik.FLIER_VIEWS)
