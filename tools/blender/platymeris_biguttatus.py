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
EDGE = (0.16, 0.10, 0.08)   # connexivum black-brown (photos)
LEG = (0.08, 0.07, 0.06)
RING = (0.95, 0.68, 0.12)
BASE = 0.08
HIP = BASE + 0.02


def wings_col(co, n):
    c = BLACK
    for s in (-1, 1):   # one round cream spot on each corium, at the front third (photos)
        d = (co.x - s * 0.058) ** 2 / 0.033 ** 2 + (co.y + 0.045) ** 2 / 0.036 ** 2
        if False and d < 0.7:
            c = nh.lerp(SPOT, BLACK, 0.5)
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
                    (0, 0.36, BASE + 0.065, 0.04, 0.015), (0, 0.38, BASE + 0.065, 0.0, 0.0)], sides=48, power=2.6, steps=16),
           wings_col)
    # the two round cream spots as shallow lenses just breaking the wing surface (vertex colour
    # alone gives square, faceted spots); the lens's cut with the wing gives a clean round edge
    spot = ik.shade(SPOT, 0.3, power=8)
    for sg in (-1, 1):
        mb.add(nh.uv_ellipsoid((sg * 0.058, -0.045, BASE + 0.1065), (0.030, 0.033, 0.009), 20, 8), spot)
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
    pairs = [
        ((0.06, -0.20), (0.16, -0.26, BASE + 0.10), (0.20, -0.36, 0.03), (0.22, -0.40), 0, (0.022, 0.02, 0.01, 0.005)),
        ((0.08, -0.10), (0.22, -0.08, BASE + 0.10), (0.27, 0.0, 0.03), (0.29, 0.04), 1),
        ((0.08, -0.02), (0.22, 0.16, BASE + 0.10), (0.27, 0.32, 0.03), (0.28, 0.40), 2),
    ]
    # black legs with a broad yellow-orange ring round each knee (end of the femur, base of the
    # tibia), as in every photo
    knees = [Vector((sg * p[1][0], p[1][1], p[1][2])) for p in pairs for sg in (-1, 1)]
    legsh = ik.shade(LEG, 0.45, power=12)
    ringsh = ik.shade(RING, 0.4, power=10)

    def leg_col(co, n):
        v = Vector(co)
        return ringsh(co, n) if min((v - k).length for k in knees) < 0.03 else legsh(co, n)
    feet = hk.six_legs(mb, pairs, HIP, leg_col, radii=(0.016, 0.014, 0.008, 0.005), tarsi=3, spines=2)
    return ik.ground_finish(mb, "TwoSpottedAssassinBug", HIP, roughness=0.3, feet=feet)


if __name__ == "__main__":
    nh.run(build, "TwoSpottedAssassinBug", **ik.GROUND_VIEWS)
