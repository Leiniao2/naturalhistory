"""
Procedural Archaboilus musicus (Middle Jurassic hagloid "katydid") standing, for map colonies.

A big katydid-like ensiferan whose forewings (tegmina) were about 7 cm long, held folded like
a tent over the back and reaching well past the abdomen; leafy brown with rows of dark spots and
a stridulatory file near the base where the male rubbed the wings together to sing. A heavy
head with large eyes and long thread antennae; slender front and middle legs and long jumping
hind legs with thick thighs.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/archaboilus_musicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archaboilus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BODY = (0.45, 0.36, 0.20)
BODY_D = (0.28, 0.21, 0.11)
TEG = (0.55, 0.47, 0.28)
TEG_L = (0.68, 0.60, 0.38)
SPOT = (0.20, 0.14, 0.07)
VEIN = (0.30, 0.23, 0.12)
LEG = (0.50, 0.40, 0.22)
BASE = 0.10
HIP = BASE + 0.02


def teg_col(u, v):
    c = nh.lerp(TEG, TEG_L, v * 0.6)
    f = noise.noise(Vector((u * 9.0, v * 4.0, 3.3)))
    if f > 0.18 and 0.12 < u < 0.97:
        c = SPOT
    if u < 0.22 and v > 0.55:
        c = nh.lerp(c, (0.78, 0.70, 0.50), 0.6)   # pale mirror / file area near the base
    return c


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(BODY, BODY_D, -0.12, 0.30, 8, edge_frac=0.2, gloss=0.35)
    # head hypognathous: a tall, blunt vertical face (mouthparts pointing down), not a snout
    mb.add(ik.body([(0, -0.415, BASE + 0.07, 0.0, 0.0), (0, -0.41, BASE + 0.07, 0.05, 0.075),
                    (0, -0.39, BASE + 0.075, 0.07, 0.105), (0, -0.35, BASE + 0.085, 0.08, 0.10), (0, -0.24, BASE + 0.09, 0.085, 0.09),
                    (0, -0.12, BASE + 0.08, 0.08, 0.08), (0, 0.05, BASE + 0.07, 0.08, 0.075),
                    (0, 0.22, BASE + 0.06, 0.06, 0.06), (0, 0.32, BASE + 0.06, 0.03, 0.035),
                    (0, 0.35, BASE + 0.06, 0.0, 0.0)], sides=16, steps=6), col)
    # saddle-shaped pronotum
    # saddle-shaped pronotum: a shield over the thorax with lateral lobes hanging down the sides
    mb.add(nh.uv_ellipsoid((0, -0.26, BASE + 0.115), (0.082, 0.075, 0.045), 16, 10), ik.shade(BODY, 0.4, mottle=0.2))
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.068, -0.26, BASE + 0.075), (0.022, 0.065, 0.045), 10, 8), ik.shade(BODY, 0.4, mottle=0.2))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.062, -0.385, BASE + 0.125), (0.024, 0.026, 0.028), (0.12, 0.08, 0.04), (0.8, 0.6, 0.4))
        # thread antennae longer than the body, arching forward then sweeping out and back
        ik.antenna(mb, [(s * 0.03, -0.415, BASE + 0.15), (s * 0.09, -0.56, BASE + 0.26), (s * 0.17, -0.64, BASE + 0.32),
                        (s * 0.28, -0.58, BASE + 0.31), (s * 0.36, -0.36, BASE + 0.26), (s * 0.42, -0.04, BASE + 0.18),
                        (s * 0.46, 0.22, BASE + 0.10)],
                   0.006, 0.0018, LEG, segs=48)
        # jumping hind legs: thick thigh angled up and back, shin down to the foot
        hip = Vector((s * 0.07, -0.04, HIP + 0.01))
        knee = Vector((s * 0.15, 0.30, BASE + 0.22))
        ankle = Vector((s * 0.17, 0.36, 0.03))
        mb.add(kit.limb([hip, hip.lerp(knee, 0.35) + Vector((s * 0.015, 0, 0.02)), knee], [0.035, 0.04, 0.014], sides=10),
               ik.shade(BODY, 0.3, mottle=0.2))
        mb.add(nh.tube([knee, ankle], [0.012, 0.009], sides=6), ik.shade(LEG, 0.3))
        foot = Vector((s * 0.17, 0.44, 0.0))
        mb.add(nh.tube([ankle, ankle.lerp(foot, 0.5) + Vector((0, 0, 0.005)), foot], [0.009, 0.008, 0.005], sides=5), BODY_D)
    feet = hk.six_legs(mb, [
        ((0.05, -0.30), (0.14, -0.36, BASE + 0.08), (0.17, -0.42, 0.04), (0.18, -0.46), 0),
        ((0.06, -0.18), (0.18, -0.16, BASE + 0.08), (0.22, -0.12, 0.04), (0.24, -0.08), 1),
    ], HIP, LEG, radii=(0.014, 0.012, 0.008, 0.005), tarsi=3, spines=3)
    for s in (-1, 1):
        feet.append((2, Vector((s * 0.17, 0.44, 0.0))))
    # tent of leafy forewings over the back, reaching well past the abdomen
    ik.place_wing(mb, lambda: ik.wing(0.78, ik.ellipse_chord(0.20, offset=0.97, tip_round=0.3, root=0.7),
                                      teg_col, nu=16, nv=6,
                                      vein_col=VEIN, vein_w=0.0022,
                                      # leathery tegmina (opaque): long veins and a fine irregular net
                                      venation=dict(preset="tegmen", samples=48, max_cross=500), seed=5),
                  hinge=(0.0, -0.22, BASE + 0.18), sweep=90, lift=-55)
    return ik.ground_finish(mb, "Archaboilus", HIP, roughness=0.5, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Archaboilus", **ik.GROUND_VIEWS)
