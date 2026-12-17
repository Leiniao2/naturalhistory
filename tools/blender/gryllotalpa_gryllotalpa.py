"""
Procedural Gryllotalpa gryllotalpa (European mole cricket) walking, for map colonies.

A velvety brown cricket 4-5 cm long built for digging: a long, oval, armoured shield
(pronotum) over the front of the body; huge, broad, spade-like front legs with toothed
"fingers" (dactyls) like a mole's paws; short folded forewings with dark veins over the
front of a soft, plump abdomen; long folded hind wings sticking out behind like two tails, a
pair of long hairy cerci, short antennae, small eyes.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/gryllotalpa_gryllotalpa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MoleCricket.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

BROWN = (0.40, 0.26, 0.14)
DARK = (0.22, 0.13, 0.07)
BELLY = (0.62, 0.48, 0.30)
WING = (0.36, 0.25, 0.14)
LEG = (0.52, 0.36, 0.20)
BASE = 0.022  # body carried low, belly almost on the ground (photos)
HIP = BASE + 0.02


def build():
    mb = nh.MeshBuilder()
    velvet = ik.shade(BROWN, 0.25, power=6, mottle=0.08)
    # plump abdomen
    mb.add(ik.body([(0, -0.10, BASE + 0.07, 0.0, 0.0), (0, -0.08, BASE + 0.07, 0.09, 0.07),
                    (0, 0.05, BASE + 0.075, 0.115, 0.08), (0, 0.20, BASE + 0.07, 0.10, 0.07),
                    (0, 0.30, BASE + 0.06, 0.06, 0.05), (0, 0.34, BASE + 0.06, 0.0, 0.0)], sides=16, steps=6),
           hk.seg_col(BELLY, BROWN, -0.08, 0.34, 7, edge_frac=0.25, gloss=0.2))
    # big oval pronotum shield + head
    # pronotum: a long, barrel-shaped velvety shield ~1/3 of the body, the small head sunk into it
    mb.add(ik.body([(0, -0.355, BASE + 0.075, 0.0, 0.0), (0, -0.35, BASE + 0.078, 0.075, 0.062),
                    (0, -0.30, BASE + 0.082, 0.095, 0.080), (0, -0.20, BASE + 0.084, 0.10, 0.085),
                    (0, -0.11, BASE + 0.082, 0.095, 0.080), (0, -0.07, BASE + 0.08, 0.085, 0.072),
                    (0, -0.065, BASE + 0.08, 0.0, 0.0)], sides=18, steps=5),
           ik.shade(nh.lerp(BROWN, DARK, 0.35), 0.4, power=10, mottle=0.06))
    mb.add(nh.uv_ellipsoid((0, -0.375, BASE + 0.062), (0.05, 0.05, 0.042), 14, 8), velvet)
    # short forewings over the front of the abdomen, long folded hind wings as "tails"
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.05, 0.02, BASE + 0.135), (0.07, 0.13, 0.018), 12, 6), ik.shade(WING, 0.3))
        mb.add(nh.tube([(s * 0.015, -0.05, BASE + 0.15), (s * 0.02, 0.20, BASE + 0.14), (s * 0.02, 0.40, BASE + 0.10)],
                       [0.018, 0.016, 0.006], sides=6), ik.shade(DARK, 0.3))
        hk.filament(mb, [(s * 0.03, 0.33, BASE + 0.06), (s * 0.08, 0.42, BASE + 0.07), (s * 0.12, 0.50, BASE + 0.06)],
                    0.009, 0.004, LEG, segs=7)
        ik.compound_eye(mb, (s * 0.036, -0.388, BASE + 0.078), (0.010, 0.013, 0.009), (0.06, 0.05, 0.04))
        ik.antenna(mb, [(s * 0.02, -0.41, BASE + 0.065), (s * 0.07, -0.50, BASE + 0.10), (s * 0.13, -0.55, BASE + 0.09)],
                   0.006, 0.003, LEG, segs=12)
        # spade-like front legs: stout femur, broad flat toothed tibia held out in front
        hip = Vector((s * 0.06, -0.30, HIP))
        knee = Vector((s * 0.12, -0.37, BASE + 0.03))
        mb.add(kit.limb([hip, hip.lerp(knee, 0.5) + Vector((0, 0, 0.01)), knee], [0.03, 0.035, 0.03], sides=10), velvet)
        palm = knee + Vector((s * 0.0, -0.07, -0.02))
        mb.add(nh.uv_ellipsoid(tuple(knee.lerp(palm, 0.5)), (0.055, 0.045, 0.02), 12, 6), ik.shade(DARK, 0.4))
        for k in range(4):                         # dactyls: the digging teeth
            b = palm + Vector((s * (0.035 - 0.022 * k), 0.0, 0.0))
            hk.stub(mb, b + Vector((0, 0.015, 0.012)), b + Vector((s * 0.01, -0.035, -0.035)), 0.013, DARK)
    feet = []
    for s in (-1, 1):
        for k in range(4):
            feet.append((0, Vector((s * (0.15 - 0.022 * k), -0.49, 0.0))))
    feet += hk.six_legs(mb, [
        ((0.07, -0.12), (0.17, -0.10, BASE + 0.06), (0.21, -0.04, 0.025), (0.23, 0.0), 1),
        ((0.07, -0.04), (0.17, 0.12, BASE + 0.08), (0.20, 0.24, 0.025), (0.21, 0.30), 2,
         (0.025, 0.02, 0.01, 0.005)),
    ], HIP, LEG, radii=(0.016, 0.013, 0.008, 0.005), tarsi=3, spines=3)
    # the forewings' veins: a leathery tegmen (opaque) draped over the top of each, with the
    # long dark veins and the irregular net between them of a cricket's forewing
    rx, ry, rz = 0.07, 0.13, 0.018
    span = 2 * ry * 0.95

    def teg_chord(u):
        hw = max(0.95 * rx * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)), rx * 0.03)
        return (-hw, hw)

    def teg_dome(u, v):  # the ellipsoid's top, as a lift over the wing plane (its equator)
        f, b = teg_chord(u)
        dx, dy = -(f + (b - f) * v), u * span - span / 2
        return rz * math.sqrt(max(0.0, 1 - (dx / rx) ** 2 - (dy / ry) ** 2)) + 0.003

    ik.place_wing(mb, lambda: ik.wing(span, teg_chord, lambda u, v: ik.darker(WING, 1.08 - 0.12 * v), nu=12, nv=6,
                                      thickness=0.002, bend=teg_dome, vein_col=(0.20, 0.13, 0.07), vein_w=0.0015,
                                      venation=dict(preset="tegmen", n_long=6, cross=0.075, depth=1, samples=28), seed=141),
                  hinge=(0.05, 0.02 - span / 2, BASE + 0.135), sweep=90)
    return ik.ground_finish(mb, "MoleCricket", HIP, roughness=0.6, feet=feet[-4:])


if __name__ == "__main__":
    nh.run(build, "MoleCricket", **ik.GROUND_VIEWS)
