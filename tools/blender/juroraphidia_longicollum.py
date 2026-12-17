"""
Procedural Juroraphidia longicollum (Middle Jurassic snakefly, Inner Mongolia, China) in flight,
for map swarms. A snakefly: a long, narrow 'neck' (the stretched first thorax segment) carrying a
flat, tapering head with chewing jaws, four clear, net-veined wings of near equal size with a dark
spot near the tip, a slender dark body and, in the female, a long thin egg-laying spike. Drawn as
a dark brown insect with glassy, dark-veined wings.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/juroraphidia_longicollum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Juroraphidia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.13, 0.08, 0.05)
NECK = (0.30, 0.18, 0.08)
LEG = (0.50, 0.36, 0.18)
MEMBRANE = (0.76, 0.79, 0.77)
STIGMA = (0.12, 0.08, 0.05)
VEIN = (0.14, 0.10, 0.07)


def stigma(u, v):
    return 0.69 < u < 0.86 and v < 0.21  # on the membrane grid's faces and corners


def wing_col(u, v):
    if stigma(u, v):
        return STIGMA
    return MEMBRANE


# clear see-through membranes (nh_model.WING_ALPHA) with a net of fine dark veins, the dark
# pterostigma opaque; fore and hind wings differ a little
FORE_VEINS = dict(preset="net", n_long=7, cross=0.048, samples=40)
HIND_VEINS = dict(preset="net", n_long=6, cross=0.050, samples=40)


def build():
    mb = nh.MeshBuilder()
    bc = ik.shade(BODY, 0.55, power=12)
    # thorax (wing-bearing part) and slender abdomen
    # snakefly abdomen: slender, a little flattened, widest at segments 3-5 and tapering to the tip,
    # pale intersegmental rings
    mb.add(ik.body([(0, -0.10, 0.02, 0.0, 0.0), (0, -0.09, 0.02, 0.042, 0.045), (0, -0.02, 0.022, 0.054, 0.05),
                    (0, 0.05, 0.012, 0.038, 0.034), (0, 0.16, 0.004, 0.046, 0.032), (0, 0.28, -0.004, 0.036, 0.026),
                    (0, 0.36, -0.01, 0.02, 0.018), (0, 0.40, -0.01, 0.0, 0.0)], sides=18),
           lambda co, n: nh.lerp(bc(co, n), (0.50, 0.40, 0.24), 0.6) if co.y > 0.06 and ((co.y * 20) % 1.0) < 0.08 else bc(co, n))
    # ovipositor
    mb.add(kit.limb([(0, 0.38, -0.01), (0, 0.48, 0.0), (0, 0.58, 0.02)], [0.008, 0.006, 0.003], sides=5), ik.shade(NECK, 0.4))
    # the long neck (prothorax) and flat head
    mb.add(kit.limb([(0, -0.09, 0.02), (0, -0.18, 0.04), (0, -0.28, 0.06)], [0.026, 0.022, 0.026], sides=10), ik.shade(NECK, 0.45))
    mb.add(ik.body([(0, -0.40, 0.06, 0.0, 0.0), (0, -0.39, 0.06, 0.025, 0.015), (0, -0.35, 0.06, 0.045, 0.025),
                    (0, -0.30, 0.06, 0.05, 0.028), (0, -0.27, 0.06, 0.03, 0.02), (0, -0.26, 0.06, 0.0, 0.0)],
                   sides=12, power=2.4), bc)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.04, -0.355, 0.07), (0.016, 0.02, 0.018), (0.05, 0.04, 0.03))
        mb.add(kit.limb([(s * 0.015, -0.395, 0.055), (s * 0.02, -0.42, 0.05), (s * 0.005, -0.43, 0.05)], [0.007, 0.005, 0.002], sides=5),
               ik.shade((0.25, 0.12, 0.05), 0.4))
        ik.antenna(mb, [(s * 0.02, -0.39, 0.075), (s * 0.06, -0.47, 0.10), (s * 0.10, -0.54, 0.09)], 0.004, 0.003, BODY, segs=14)
        for y, d in ((-0.24, -0.03), (-0.06, 0.02), (-0.01, 0.08)):
            h = Vector((s * 0.02, y, 0.0 if y < -0.1 else -0.02))
            k = h + Vector((s * 0.05, d, -0.03))
            a = k + Vector((s * 0.01, 0.06, -0.04))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.03, -0.01))], [0.006, 0.006, 0.004, 0.003], LEG, tarsi=3, claw=False)
    ik.place_wing(mb, lambda: ik.wing(0.64, ik.ellipse_chord(0.17, offset=0.3, tip_round=0.35, root=0.3), wing_col,
                                      nu=20, nv=5, vein_col=VEIN, vein_w=0.0019, clear=True, solid=stigma,
                                      venation=FORE_VEINS, seed=31),
                  hinge=(0.03, -0.07, 0.04), sweep=4, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.58, ik.ellipse_chord(0.16, offset=0.3, tip_round=0.35, root=0.3), wing_col,
                                      nu=20, nv=5, vein_col=VEIN, vein_w=0.0019, clear=True, solid=stigma,
                                      venation=HIND_VEINS, seed=32),
                  hinge=(0.03, 0.0, 0.035), sweep=20, lift=4)
    return ik.flier_finish(mb, "Juroraphidia", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Juroraphidia", **ik.FLIER_VIEWS)
