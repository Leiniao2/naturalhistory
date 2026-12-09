"""
Procedural Dasyleptus lucasi (Monura, Late Carboniferous - Triassic) walking, for map colonies.

A slender wingless insect up to 3 cm long, related to the bristletails: a humped, cylindrical,
scaly grey-brown body, a small head with big eyes, long leg-like maxillary palps reaching
forward and medium antennae; under every abdominal segment a pair of small leg-like styli; no
side cerci, only one long median tail filament.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/dasyleptus_lucasi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dasyleptus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.42, 0.34, 0.24)
EDGE = (0.22, 0.17, 0.11)
LEG = (0.55, 0.46, 0.32)
BASE = 0.07
HIP = BASE + 0.02


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(BODY, EDGE, -0.26, 0.30, 11, edge_frac=0.22, gloss=0.35, mottle=0.12, tail=(0.50, 0.42, 0.30))
    # humped thorax, tapering abdomen
    mb.add(ik.body([(0, -0.36, BASE + 0.035, 0.0, 0.0), (0, -0.35, BASE + 0.04, 0.035, 0.035),
                    (0, -0.30, BASE + 0.05, 0.05, 0.045), (0, -0.24, BASE + 0.07, 0.06, 0.065),
                    (0, -0.12, BASE + 0.075, 0.065, 0.07), (0, 0.0, BASE + 0.06, 0.058, 0.058),
                    (0, 0.14, BASE + 0.045, 0.045, 0.045), (0, 0.26, BASE + 0.035, 0.03, 0.03),
                    (0, 0.31, BASE + 0.03, 0.018, 0.018), (0, 0.33, BASE + 0.03, 0.0, 0.0)], sides=14, steps=8), col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.028, -0.335, BASE + 0.06), (0.018, 0.02, 0.018), (0.08, 0.06, 0.04))
        ik.antenna(mb, [(s * 0.012, -0.36, BASE + 0.06), (s * 0.05, -0.44, BASE + 0.09), (s * 0.09, -0.46, BASE + 0.10)],
                   0.006, 0.003, LEG, segs=12)
        # long leg-like maxillary palps reaching down and forward
        ik.antenna(mb, [(s * 0.02, -0.36, BASE + 0.025), (s * 0.05, -0.42, BASE + 0.03), (s * 0.06, -0.46, 0.012)],
                   0.008, 0.006, LEG, segs=5)
        # abdominal styli: small leg-like stubs under each segment
        for k in range(8):
            y = 0.03 + k * 0.035
            w = 0.05 - k * 0.004
            hk.stub(mb, (s * w * 0.6, y, BASE + 0.02), (s * w * 0.9, y + 0.02, BASE - 0.025), 0.006, EDGE)
    # one long median tail filament
    hk.filament(mb, [(0, 0.32, BASE + 0.03), (0, 0.45, BASE + 0.045), (0, 0.52, BASE + 0.05), (0, 0.60, BASE + 0.045)],
                0.008, 0.003, LEG, segs=18)
    feet = hk.six_legs(mb, [
        ((0.03, -0.27), (0.10, -0.32, BASE + 0.05), (0.13, -0.36, 0.03), (0.15, -0.40), 0),
        ((0.035, -0.19), (0.14, -0.15, BASE + 0.05), (0.18, -0.07, 0.03), (0.20, -0.03), 1),
        ((0.035, -0.10), (0.13, 0.08, BASE + 0.05), (0.15, 0.20, 0.03), (0.16, 0.27), 2),
    ], HIP, LEG, radii=(0.013, 0.011, 0.007, 0.004), tarsi=3)
    return ik.ground_finish(mb, "Dasyleptus", HIP, roughness=0.5, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Dasyleptus", **ik.GROUND_VIEWS)
