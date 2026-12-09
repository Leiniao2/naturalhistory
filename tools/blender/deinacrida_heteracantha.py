"""
Procedural Deinacrida heteracantha (wetapunga, Little Barrier Island giant weta) standing, for
map colonies.

One of the heaviest insects: up to 10 cm long, wingless, with a bulky, arched body of shiny
overlapping plates, chestnut-brown with pale yellowish rear edges; a big rounded head with
small eyes and very long thin antennae; a smooth shield (pronotum) behind the head; long,
heavy hind legs with rows of big spines on the shins, held angled up beside the body.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/deinacrida_heteracantha.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Wetapunga.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

BROWN = (0.36, 0.20, 0.09)
PALE = (0.70, 0.55, 0.30)
DARK = (0.18, 0.10, 0.05)
LEG = (0.55, 0.38, 0.20)
SPINE = (0.15, 0.08, 0.04)
BASE = 0.07
HIP = BASE + 0.02


def build():
    mb = nh.MeshBuilder()
    plates = hk.seg_col(BROWN, PALE, -0.20, 0.36, 9, edge_frac=0.2, gloss=0.45, tail=(0.42, 0.25, 0.11))
    # arched, bulky body
    mb.add(ik.body([(0, -0.30, BASE + 0.08, 0.0, 0.0), (0, -0.28, BASE + 0.085, 0.08, 0.075),
                    (0, -0.20, BASE + 0.10, 0.11, 0.10), (0, -0.05, BASE + 0.11, 0.13, 0.115),
                    (0, 0.12, BASE + 0.105, 0.135, 0.11), (0, 0.27, BASE + 0.09, 0.10, 0.09),
                    (0, 0.36, BASE + 0.07, 0.05, 0.05), (0, 0.39, BASE + 0.065, 0.0, 0.0)], sides=18, steps=8), plates)
    # pronotum shield and big head
    mb.add(nh.uv_ellipsoid((0, -0.25, BASE + 0.13), (0.12, 0.09, 0.08), 16, 8), ik.shade(BROWN, 0.5, power=12))
    mb.add(nh.uv_ellipsoid((0, -0.36, BASE + 0.10), (0.085, 0.07, 0.08), 14, 8), ik.shade(BROWN, 0.45, power=12))
    mb.add(nh.uv_ellipsoid((0, -0.42, BASE + 0.05), (0.05, 0.03, 0.035), 10, 6), DARK)    # jaws
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.06, -0.39, BASE + 0.14), (0.018, 0.018, 0.022), (0.05, 0.03, 0.02))
        ik.antenna(mb, [(s * 0.03, -0.42, BASE + 0.15), (s * 0.10, -0.55, BASE + 0.25), (s * 0.24, -0.66, BASE + 0.28),
                        (s * 0.40, -0.70, BASE + 0.22), (s * 0.52, -0.66, BASE + 0.14)], 0.008, 0.003, LEG, segs=30)
        # short cerci
        hk.stub(mb, (s * 0.03, 0.37, BASE + 0.07), (s * 0.06, 0.45, BASE + 0.08), 0.012, BROWN)
        # big hind legs: thick thigh angled up along the body, spiny shin down to the ground
        hip = Vector((s * 0.10, 0.02, HIP + 0.02))
        knee = Vector((s * 0.20, 0.30, BASE + 0.26))
        ankle = Vector((s * 0.23, 0.42, 0.03))
        foot = Vector((s * 0.24, 0.50, 0.0))
        mb.add(kit.limb([hip, hip.lerp(knee, 0.4) + Vector((s * 0.02, 0, 0.02)), knee], [0.04, 0.045, 0.018], sides=10),
               ik.shade(LEG, 0.4, power=10))
        mb.add(nh.tube([knee, ankle], [0.016, 0.012], sides=7), ik.shade(LEG, 0.3))
        for k in range(5):
            b = knee.lerp(ankle, 0.15 + 0.17 * k)
            hk.stub(mb, b, b + Vector((s * 0.035, 0.03, 0.02)), 0.008, SPINE)
            hk.stub(mb, b, b + Vector((-s * 0.01, 0.04, 0.025)), 0.007, SPINE)
        mb.add(nh.tube([ankle, ankle.lerp(foot, 0.5) + Vector((0, 0, 0.008)), foot], [0.012, 0.011, 0.006], sides=6), DARK)
    feet = hk.six_legs(mb, [
        ((0.07, -0.26), (0.17, -0.32, BASE + 0.10), (0.22, -0.40, 0.03), (0.24, -0.44), 0),
        ((0.09, -0.14), (0.22, -0.10, BASE + 0.10), (0.28, -0.02, 0.03), (0.30, 0.02), 1),
    ], HIP, LEG, radii=(0.02, 0.017, 0.011, 0.006), tarsi=3, spines=3, spine_col=SPINE)
    for s in (-1, 1):
        feet.append((2, Vector((s * 0.24, 0.50, 0.0))))
    return ik.ground_finish(mb, "Wetapunga", HIP, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Wetapunga", **ik.GROUND_VIEWS)
