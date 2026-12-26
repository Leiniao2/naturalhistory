"""
Procedural New World screwworm fly (Cochliomyia hominivorax) in flight, for map swarms.

A stout blowfly about 1 cm long, metallic blue-green to bronze over the thorax and
abdomen, with a pale orange face and large, deep orange-red eyes that nearly meet
on top of the head. Clear wings and short bristly legs. The female is drawn to the
smell of any wound, however small, on a warm-blooded animal, and lays a mass of up
to a few hundred eggs at its edge; unlike most blowfly maggots, which eat only dead
tissue, her larvae tear into and devour living flesh with sharp mouth-hooks,
enlarging the wound as they feed - the behaviour that gives the species its name
(hominivorax, "man-eater").
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/cochliomyia_hominivorax.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ScrewwormFly.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

METAL_BLUE = (0.10, 0.22, 0.26)
METAL_GREEN = (0.14, 0.30, 0.16)
BRONZE = (0.30, 0.22, 0.09)
FACE = (0.82, 0.56, 0.30)
EYE = (0.58, 0.14, 0.05)
LEG = (0.14, 0.10, 0.08)
WING = (0.78, 0.78, 0.74)
VEIN = (0.20, 0.16, 0.12)

A0, A1 = -0.02, 0.21


def body_col(co, n):
    c = nh.lerp(METAL_BLUE, METAL_GREEN, 0.5 + 0.5 * math.sin(co.x * 18))
    c = nh.lerp(c, BRONZE, 0.35 * max(0.0, n.z))
    c = nh.lerp(c, ik.darker(c, 0.55), max(0.0, -n.z) * 0.45)
    return nh.lerp(c, (0.85, 0.95, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 7 * 0.55)


def wing_col(u, v):
    return WING


def build():
    mb = nh.MeshBuilder()
    # humped, bristly thorax
    mb.add(nh.uv_ellipsoid((0, -0.075, 0.015), (0.062, 0.085, 0.062), 16, 10), body_col)
    for k in range(5):
        for s in (-1, 1):
            b = Vector((s * 0.045, -0.13 + 0.03 * k, 0.05))
            mb.add(ik.kit.cone(b, b + Vector((s * 0.012, 0.018, 0.022)), 0.0035, sides=4), (0.05, 0.04, 0.03))
    # rounded abdomen
    mb.add(ik.body([(0, A0, 0.005, 0.0, 0.0), (0, A0 + 0.015, 0.005, 0.044, 0.042), (0, 0.06, 0.0, 0.052, 0.046),
                    (0, 0.13, -0.008, 0.044, 0.038), (0, A1, -0.012, 0.0, 0.0)], sides=16), body_col)
    # head: large eyes nearly meeting at the top (holoptic male-like), pale orange face
    mb.add(nh.uv_ellipsoid((0, -0.18, 0.01), (0.052, 0.038, 0.044), 12, 8), ik.shade(FACE, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.034, -0.185, 0.028), (0.034, 0.034, 0.040), EYE)
        ik.antenna(mb, [(s * 0.01, -0.205, 0.045), (s * 0.016, -0.225, 0.04)], 0.006, 0.0035, (0.2, 0.15, 0.1), segs=3)
        for y, d, fwd in ((-0.11, -0.05, -0.03), (-0.07, 0.0, 0.0), (-0.03, 0.05, 0.04)):
            h = Vector((s * 0.04, y, -0.03))
            k = h + Vector((s * 0.06, d * 1.2, -0.06))
            a = k + Vector((s * 0.012, fwd * 1.2, -0.085))
            ik.leg(mb, [h, k, a, a + Vector((0, fwd * 0.7 - 0.01, 0.02))], [0.010, 0.0085, 0.0062, 0.003], LEG,
                   tarsi=4, claw=True, spines=2, spine_col=(0.05, 0.04, 0.03))
    ik.place_wing(mb, lambda: ik.wing(0.30, ik.ellipse_chord(0.105, offset=0.28, tip_round=0.32, root=0.32), wing_col,
                                      nu=26, nv=7, thickness=0.0035, clear=True, vein_col=VEIN, vein_w=0.0018,
                                      venation=dict(n_long=5, forks=0.4, cross=0.07, open_cells=3.0, wobble=0.007,
                                                    samples=30), seed=203),
                  hinge=(0.045, -0.085, 0.045), sweep=18, lift=10)
    for s in (-1, 1):  # halteres
        base = Vector((s * 0.035, -0.02, 0.01))
        tip = base + Vector((s * 0.022, 0.018, -0.012))
        mb.add(nh.tube([base, tip], [0.005, 0.0035], sides=4), (0.6, 0.55, 0.45))
        mb.add(nh.uv_ellipsoid(tip, (0.008, 0.008, 0.0075), 6, 4), (0.6, 0.55, 0.45))
    return ik.flier_finish(mb, "ScrewwormFly", roughness=0.25)


if __name__ == "__main__":
    nh.run(build, "ScrewwormFly", **ik.FLIER_VIEWS)
