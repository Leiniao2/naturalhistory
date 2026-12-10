"""
Procedural Satanas gigas (giant robber fly, Central Asia and the Caucasus) in flight, for map
swarms. One of the largest robber flies, about 5-6 cm long: a humped, bristly thorax, a big
head with widely separated bulging eyes and a dense moustache of bristles over a short, stout
stabbing beak, strong spiny legs held forward like a basket for snatching prey in the air, a
long tapering abdomen and smoky brown wings. Black with grey dusting.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/satanas_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantRobberFly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BLACK = (0.07, 0.06, 0.06)
GREY = (0.42, 0.40, 0.36)
LEG = (0.10, 0.08, 0.07)
EYE = (0.20, 0.16, 0.10)
WING = (0.44, 0.35, 0.25)        # smoky brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.15, 0.10, 0.06)
A0, A1 = 0.02, 0.48


def abd_col(co, n):
    t = (co.y - A0) / (A1 - A0)
    c = GREY if (t * 7) % 1.0 < 0.2 and n.z > -0.3 else BLACK
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (0.9, 0.9, 0.85), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def build():
    mb = nh.MeshBuilder()
    blk = ik.shade(BLACK, 0.4)
    # humped thorax with grey dusting on top
    mb.add(nh.uv_ellipsoid((0, -0.10, 0.02), (0.075, 0.12, 0.085), 16, 10),
           lambda co, n: ik.shade(GREY, 0.3)(co, n) if n.z > 0.6 and abs(co.x) > 0.015 else blk(co, n))
    for k in range(6):  # thorax bristles
        for s in (-1, 1):
            b = Vector((s * 0.05, -0.16 + 0.03 * k, 0.07))
            mb.add(kit.cone(b, b + Vector((s * 0.02, 0.03, 0.04)), 0.005, sides=4), BLACK, smooth=False)
    # long tapering abdomen
    mb.add(ik.body([(0, A0, 0.0, 0.0, 0.0), (0, A0 + 0.01, 0.0, 0.05, 0.05), (0, 0.10, -0.01, 0.06, 0.055),
                    (0, 0.25, -0.02, 0.05, 0.045), (0, 0.40, -0.03, 0.03, 0.03), (0, A1, -0.035, 0.0, 0.0)], sides=12), abd_col)
    # head with bulging eyes, bearded face, short stout beak
    mb.add(nh.uv_ellipsoid((0, -0.25, 0.0), (0.07, 0.04, 0.06), 12, 8), blk)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.055, -0.26, 0.015), (0.035, 0.035, 0.05), EYE)
        ik.antenna(mb, [(s * 0.008, -0.285, 0.055), (s * 0.015, -0.32, 0.08)], 0.006, 0.004, BLACK, segs=3)
    for k in range(9):  # moustache
        x = -0.03 + 0.0075 * k
        b = Vector((x, -0.285, -0.01 - 0.01 * abs(x) * 10))
        mb.add(kit.cone(b, b + Vector((x * 0.6, -0.04, -0.01)), 0.006, sides=4), (0.80, 0.70, 0.45), smooth=False)
    mb.add(kit.cone((0, -0.28, -0.035), (0, -0.33, -0.06), 0.013, sides=6), BLACK)
    # strong spiny legs, the front ones reaching forward
    for s in (-1, 1):
        for y, d, fwd in ((-0.16, -0.08, -0.06), (-0.10, 0.0, 0.0), (-0.04, 0.08, 0.06)):
            h = Vector((s * 0.045, y, -0.05))
            k = h + Vector((s * 0.06, d, -0.03))
            a = k + Vector((s * 0.01, fwd, -0.07))
            ik.leg(mb, [h, k, a, a + Vector((0, fwd * 0.6 - 0.01, 0.02))], [0.013, 0.012, 0.009, 0.004], LEG, tarsi=4,
                   claw=True, spines=3)
    ik.place_wing(mb, lambda: ik.wing(0.55, ik.ellipse_chord(0.13, offset=0.25, tip_round=0.3, root=0.3, skew=0.2),
                                      lambda u, v: ik.darker(WING, 1.0 - 0.3 * u),
                                      nu=14, nv=5, vein_col=VEIN, vein_w=0.0021, clear=True,
                                      # a fly's few veins: long veins, a handful of closed cells
                                      venation=dict(preset="sparse", n_long=6, cross=0.15, samples=40), seed=91),
                  hinge=(0.06, -0.12, 0.06), sweep=22, lift=12)
    return ik.flier_finish(mb, "GiantRobberFly", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "GiantRobberFly", **ik.FLIER_VIEWS)
