"""
Procedural Lepisma saccharinum (silverfish) running, for map colonies.

A flat, carrot-shaped wingless insect about 1 cm long, broadest at the thorax and tapering to
the tail, covered in shiny silver-grey scales; long thin antennae, tiny eyes, short legs set
wide, and three long bristly tail filaments (two cerci and a median filament) spreading behind.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/lepisma_saccharinum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Silverfish.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402

SILVER = (0.62, 0.62, 0.62)
EDGE = (0.36, 0.34, 0.33)
TAIL = (0.55, 0.52, 0.48)
LEG = (0.70, 0.64, 0.55)
BASE = 0.035
HIP = BASE + 0.01


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(SILVER, EDGE, -0.22, 0.30, 12, edge_frac=0.18, gloss=0.8, power=8, tail=(0.56, 0.56, 0.58))
    # flat carrot-shaped body: rows (x, y, z, half width, half height)
    mb.add(ik.body([(0, -0.33, BASE + 0.02, 0.0, 0.0), (0, -0.32, BASE + 0.022, 0.05, 0.02),
                    (0, -0.27, BASE + 0.03, 0.085, 0.03), (0, -0.18, BASE + 0.035, 0.11, 0.035),
                    (0, -0.08, BASE + 0.034, 0.10, 0.033), (0, 0.05, BASE + 0.03, 0.08, 0.028),
                    (0, 0.18, BASE + 0.026, 0.055, 0.024), (0, 0.28, BASE + 0.022, 0.03, 0.018),
                    (0, 0.31, BASE + 0.02, 0.012, 0.012), (0, 0.32, BASE + 0.02, 0.0, 0.0)], sides=16, power=2.4, steps=8), col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.04, -0.30, BASE + 0.035), (0.012, 0.012, 0.01), (0.10, 0.08, 0.06))
        ik.antenna(mb, [(s * 0.02, -0.33, BASE + 0.03), (s * 0.08, -0.44, BASE + 0.06), (s * 0.17, -0.52, BASE + 0.06),
                        (s * 0.25, -0.55, BASE + 0.04)], 0.006, 0.0025, TAIL, segs=22)
        # cerci: spreading side tails
        hk.filament(mb, [(s * 0.01, 0.31, BASE + 0.02), (s * 0.07, 0.40, BASE + 0.03), (s * 0.15, 0.50, BASE + 0.03)],
                    0.006, 0.0025, TAIL, segs=14)
    hk.filament(mb, [(0, 0.31, BASE + 0.02), (0, 0.42, BASE + 0.035), (0, 0.53, BASE + 0.035)], 0.006, 0.0025, TAIL, segs=14)
    feet = hk.six_legs(mb, [
        ((0.07, -0.24), (0.14, -0.26, BASE + 0.03), (0.18, -0.29, 0.015), (0.20, -0.31), 0),
        ((0.08, -0.15), (0.17, -0.12, BASE + 0.03), (0.21, -0.07, 0.015), (0.23, -0.04), 1),
        ((0.08, -0.06), (0.16, 0.06, BASE + 0.03), (0.19, 0.14, 0.015), (0.20, 0.20), 2),
    ], HIP, LEG, radii=(0.014, 0.011, 0.007, 0.004), tarsi=2)
    return ik.ground_finish(mb, "Silverfish", HIP, roughness=0.3, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Silverfish", **ik.GROUND_VIEWS)
