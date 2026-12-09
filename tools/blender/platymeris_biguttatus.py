"""
Procedural Platymeris biguttatus (two-spotted assassin bug) walking, for map colonies.

A glossy black assassin bug about 4 cm long: a narrow, elongated head with a constricted
"neck", bulging eyes, long thin antennae and a stout, curved, three-segmented beak folded
under it; a broad spiny pronotum; the wings folded flat over the abdomen, each with one big
cream-white spot (two together); the flat edges of the abdomen showing at the sides; long
black legs, the front ones thicker for gripping prey.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/platymeris_biguttatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TwoSpottedAssassinBug.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

BLACK = (0.06, 0.05, 0.05)
SPOT = (0.92, 0.85, 0.62)
EDGE = (0.30, 0.10, 0.06)
LEG = (0.08, 0.07, 0.06)
BASE = 0.08
HIP = BASE + 0.02


def wings_col(co, n):
    c = BLACK
    for s in (-1, 1):
        if (co.x - s * 0.06) ** 2 / 0.05 ** 2 + (co.y - 0.03) ** 2 / 0.075 ** 2 < 1.0 and n.z > 0.2:
            c = SPOT
    c = nh.lerp(c, ik.darker(c, 0.5), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (0.9, 0.9, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 14 * 0.6)


def build():
    mb = nh.MeshBuilder()
    gloss = ik.shade(BLACK, 0.6, power=14)
    # abdomen with its flat edges (connexivum) showing beside the wings
    mb.add(ik.body([(0, -0.10, BASE + 0.04, 0.0, 0.0), (0, -0.08, BASE + 0.04, 0.12, 0.04),
                    (0, 0.08, BASE + 0.045, 0.15, 0.05), (0, 0.24, BASE + 0.04, 0.12, 0.045),
                    (0, 0.33, BASE + 0.035, 0.05, 0.03), (0, 0.35, BASE + 0.035, 0.0, 0.0)], sides=16, steps=6),
           hk.seg_col(BLACK, EDGE, -0.08, 0.34, 6, edge_frac=0.3, gloss=0.4))
    # wings folded flat on top with the two big spots
    mb.add(ik.body([(0, -0.16, BASE + 0.08, 0.0, 0.0), (0, -0.14, BASE + 0.08, 0.10, 0.025),
                    (0, 0.05, BASE + 0.085, 0.13, 0.03), (0, 0.26, BASE + 0.075, 0.10, 0.025),
                    (0, 0.36, BASE + 0.065, 0.04, 0.015), (0, 0.38, BASE + 0.065, 0.0, 0.0)], sides=32, power=2.6, steps=12),
           wings_col)
    # pronotum with spines, scutellum
    mb.add(nh.uv_ellipsoid((0, -0.20, BASE + 0.08), (0.11, 0.08, 0.055), 16, 8), gloss)
    for s in (-1, 1):
        hk.stub(mb, (s * 0.08, -0.17, BASE + 0.11), (s * 0.12, -0.15, BASE + 0.16), 0.016, BLACK)
    # neck and long narrow head
    mb.add(nh.tube([(0, -0.26, BASE + 0.08), (0, -0.30, BASE + 0.085)], [0.025, 0.02], sides=8), gloss)
    mb.add(nh.uv_ellipsoid((0, -0.37, BASE + 0.09), (0.04, 0.08, 0.035), 12, 8), gloss)
    # stout curved beak under the head
    mb.add(nh.tube([(0, -0.44, BASE + 0.07), (0, -0.46, BASE + 0.03), (0, -0.41, BASE + 0.0)], [0.014, 0.012, 0.007], sides=6),
           ik.shade((0.15, 0.10, 0.08), 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.04, -0.36, BASE + 0.10), (0.022, 0.024, 0.024), (0.05, 0.04, 0.04), (0.6, 0.55, 0.5))
        ik.antenna(mb, [(s * 0.02, -0.44, BASE + 0.11), (s * 0.06, -0.52, BASE + 0.18), (s * 0.13, -0.60, BASE + 0.18),
                        (s * 0.20, -0.64, BASE + 0.12)], 0.006, 0.003, LEG, segs=16)
    feet = hk.six_legs(mb, [
        ((0.06, -0.20), (0.16, -0.26, BASE + 0.10), (0.20, -0.36, 0.03), (0.22, -0.40), 0, (0.022, 0.02, 0.01, 0.005)),
        ((0.08, -0.10), (0.22, -0.08, BASE + 0.10), (0.27, 0.0, 0.03), (0.29, 0.04), 1),
        ((0.08, -0.02), (0.22, 0.16, BASE + 0.10), (0.27, 0.32, 0.03), (0.28, 0.40), 2),
    ], HIP, LEG, radii=(0.016, 0.014, 0.008, 0.005), tarsi=3, spines=2)
    return ik.ground_finish(mb, "TwoSpottedAssassinBug", HIP, roughness=0.3, feet=feet)


if __name__ == "__main__":
    nh.run(build, "TwoSpottedAssassinBug", **ik.GROUND_VIEWS)
