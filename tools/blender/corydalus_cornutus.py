"""
Procedural Corydalus cornutus (eastern dobsonfly, male, eastern North America) in flight,
for map swarms.

A big, soft-bodied insect with a wingspan of up to 12-14 cm. The male's flat, square head
carries enormous, slender, crossing tusk-like mandibles up to 4 cm long, used in courtship
and sparring rather than biting. Long thread-like antennae; a long brown body; four broad,
smoky grey-brown wings with a net of dark veins and scattered pale spots, held out in
flight. Its larva, the hellgrammite, is a fierce predator under stones in fast streams.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/corydalus_cornutus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EasternDobsonfly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BROWN = (0.38, 0.28, 0.16)
BROWN_DARK = (0.20, 0.14, 0.08)
WING = (0.56, 0.52, 0.44)
SPOT = (0.88, 0.86, 0.78)
VEIN = (0.22, 0.18, 0.12)
EYE = (0.10, 0.08, 0.06)


def wing_col(u, v):
    c = nh.lerp(WING, (0.48, 0.44, 0.36), u * 0.4)
    if noise.noise(Vector((u * 16, v * 7, 5.3))) > 0.38:
        c = SPOT
    return c


# smoky see-through membranes (nh_model.WING_ALPHA) under a net of fine dark veins: many
# crossveins, the longitudinal veins forking toward the margin
FORE_VEINS = dict(preset="net", n_long=8, samples=48, max_cross=600)
HIND_VEINS = dict(preset="net", n_long=9, samples=48, max_cross=600)


def build():
    mb = nh.MeshBuilder()
    body = ik.shade(BROWN, 0.3)
    mb.add(ik.body([(0, -0.20, 0.0, 0.0, 0.0), (0, -0.19, 0.0, 0.05, 0.03), (0, -0.12, 0.0, 0.055, 0.045),
                    (0, 0.0, 0.0, 0.05, 0.045), (0, 0.20, -0.01, 0.04, 0.035), (0, 0.40, -0.02, 0.03, 0.025),
                    (0, 0.48, -0.025, 0.0, 0.0)], sides=14), body)
    # flat square head
    mb.add(nh.uv_ellipsoid((0, -0.26, 0.005), (0.085, 0.06, 0.028), 16, 8), ik.shade(BROWN_DARK, 0.35))
    mand = ik.shade((0.30, 0.20, 0.10), 0.45)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.08, -0.28, 0.01), (0.02, 0.022, 0.02), EYE)
        # long slender tusk mandibles, crossing near the tips
        pts = [Vector((s * 0.035, -0.31, -0.005)), Vector((s * 0.05, -0.42, 0.0)), Vector((s * 0.03, -0.54, 0.002)),
               Vector((-s * 0.015, -0.62, 0.004 * s))]
        mb.add(kit.limb(pts, [0.016, 0.012, 0.009, 0.0], sides=6), mand)
        ik.antenna(mb, [(s * 0.04, -0.31, 0.02), (s * 0.12, -0.42, 0.06), (s * 0.20, -0.54, 0.05)], 0.005, 0.004,
                   BROWN_DARK, segs=16)
        for y, d in ((-0.15, -0.05), (-0.08, 0.03), (-0.02, 0.08)):
            h = Vector((s * 0.03, y, -0.04))
            k = h + Vector((s * 0.06, d, -0.03))
            a = k + Vector((s * 0.01, 0.05, -0.04))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.03, -0.01))], [0.009, 0.008, 0.006, 0.003], BROWN, tarsi=3, claw=False)
    ik.place_wing(mb, lambda: ik.wing(0.70, ik.ellipse_chord(0.19, offset=0.2, tip_round=0.3, root=0.4, skew=0.1), wing_col,
                                      nu=16, nv=6, vein_col=VEIN, vein_w=0.0019, clear=True, venation=FORE_VEINS, seed=21),
                  hinge=(0.04, -0.12, 0.03), sweep=4, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.21, offset=0.15, tip_round=0.3, root=0.55, skew=0.1), wing_col,
                                      nu=16, nv=6, vein_col=VEIN, vein_w=0.0019, clear=True, venation=HIND_VEINS, seed=22),
                  hinge=(0.04, -0.02, 0.025), sweep=18, lift=4)
    return ik.flier_finish(mb, "EasternDobsonfly", roughness=0.55)


if __name__ == "__main__":
    nh.run(build, "EasternDobsonfly", **ik.FLIER_VIEWS)
