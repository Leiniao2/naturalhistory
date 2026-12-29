"""
Procedural Dinohippus mexicanus (late Miocene - early Pliocene of Mexico and
the western USA), the horse genus closest to living Equus, for map colonies.

A pony-sized (~200-260 kg, ~1.3 m at the withers), one-toed horse, lofted from
measured cross-sections with nh_loft_ungulate.py: a deep chest under a clear
withers, a level back and rounded croup, a long arched neck with an upright
brush mane, a long straight-profiled head (no dished face) with broad jowls,
a flat forehead, big lateral eyes under a brow, cupped ears and a soft muzzle
with flared nostrils; slender legs with flat knees, hocks, fetlocks and single
hooves; a long hair tail. Dun coat with a dorsal stripe, darker legs, mane and
tail (inferred from wild equids). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dinohippus_mexicanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DinohippusMexicanus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_loft_ungulate as lu  # noqa: E402


class Dinohippus(lu.Ungulate):
    name = "DinohippusMexicanus"
    coat, dark, pale = (0.60, 0.46, 0.30), (0.30, 0.22, 0.15), (0.84, 0.77, 0.63)
    mane_col, legs_col, muzzle_col = (0.17, 0.12, 0.08), (0.22, 0.16, 0.11), (0.74, 0.66, 0.54)   # pale 'mealy' muzzle (inferred)

    # measured body (metres, withers 1.30 before the leg warp)
    # trunk: y, (centre z, half-width, top, bottom, top pinch, bottom pinch, squareness)
    trunk_keys = [
        (-0.76, (1.00, 0.09, 0.10, 0.13, 0.2, 0.2, 2.0)),
        (-0.68, (1.00, 0.155, 0.20, 0.25, 0.30, 0.35, 2.0)),
        (-0.52, (1.00, 0.185, 0.30, 0.31, 0.55, 0.40, 2.1)),   # withers over a deep, narrow-bottomed chest
        (-0.32, (0.98, 0.21, 0.27, 0.32, 0.35, 0.30, 2.2)),
        (-0.06, (0.96, 0.225, 0.26, 0.31, 0.25, 0.20, 2.2)),   # barrel
        (0.20, (0.97, 0.225, 0.27, 0.26, 0.20, 0.15, 2.2)),    # flank rising
        (0.42, (1.02, 0.215, 0.26, 0.23, 0.15, 0.10, 2.3)),    # croup / hip
        (0.62, (1.02, 0.18, 0.20, 0.27, 0.25, 0.05, 2.1)),     # buttock, deep and round
        (0.74, (1.01, 0.09, 0.10, 0.17, 0.3, 0.1, 2.0)),
    ]
    muscles = [((0.075, -0.71, 0.92), (0.075, 0.07, 0.11)),    # pectorals
               ((0.16, 0.50, 0.98), (0.075, 0.20, 0.22))]      # hindquarters
    neck_ctrl = [(0, -0.50, 1.02), (0, -0.74, 1.22), (0, -0.88, 1.46), (0, -0.97, 1.61)]
    neck_keys = [
        (0.0, (0.15, 0.24, 0.24, 0.35, 0.3, 2.0)),
        (0.35, (0.115, 0.19, 0.17, 0.45, 0.35, 2.0)),
        (0.70, (0.07, 0.14, 0.075, 0.45, 0.5, 2.0)),
        (1.0, (0.048, 0.085, 0.04, 0.4, 0.5, 2.0)),
    ]
    poll, pitch, head_len = (0, -1.03, 1.62), 50.0, 0.56
    # head: t, (centre u, half-width, top, bottom, pinch, bpinch, n, n of the top half), head lengths
    head_keys = [
        (0.00, (0.00, 0.105, 0.075, 0.09, 0.40, 0.3, 2.0, 2.0)),
        (0.10, (-0.02, 0.15, 0.11, 0.24, 0.20, 0.2, 2.2, 2.6)),   # jowls begin under the ear
        (0.24, (-0.08, 0.165, 0.16, 0.34, 0.05, 0.10, 2.4, 3.2)),  # broad round cheek / jowl
        (0.38, (-0.06, 0.150, 0.14, 0.26, 0.0, 0.25, 2.3, 3.4)),   # eye level: broad flat forehead
        (0.52, (-0.05, 0.118, 0.12, 0.20, 0.10, 0.30, 2.3, 2.6)),
        (0.68, (-0.05, 0.10, 0.11, 0.18, 0.20, 0.30, 2.3, 2.4)),   # straight nasal bridge (no dish)
        (0.82, (-0.05, 0.10, 0.10, 0.175, 0.25, 0.25, 2.3, 2.3)),
        (0.92, (-0.055, 0.108, 0.10, 0.17, 0.20, 0.25, 2.4, 2.3)),  # nostrils flare, soft lips
        (1.00, (-0.06, 0.078, 0.07, 0.12, 0.2, 0.2, 2.0, 2.0)),
    ]
    eye = (0.34, 0.04, 0.022, 0.28, 0.12)
    mouth = (0.76, 1.0, -0.12)
    lips = (0.91, -0.16, (0.06, 0.07, 0.04))
    alar = (0.90, 0.07, 0.03, (0.03, 0.05, 0.035))
    nostril_at = (0.92, 0.02, (0.6, 0.35))
    front_x, hind_x = 0.115, 0.12
    # joints: top, point of shoulder / stifle, elbow, knee / hock, below it, fetlock, pastern, coronet
    front_pts = [(0.85, -0.56, 1.10), (1, -0.66, 0.95), (1, -0.55, 0.74), (1, -0.57, 0.44), (1, -0.575, 0.38),
                 (1, -0.58, 0.16), (1, -0.60, 0.11), (1, -0.625, 0.06)]
    front_rad = [(0.06, 0.10), (0.072, 0.095), (0.068, 0.085), (0.046, 0.055), (0.044, 0.052), (0.031, 0.042),
                 (0.040, 0.046), (0.034, 0.038)]
    hind_pts = [(0.85, 0.42, 1.12), (1, 0.36, 0.86), (1, 0.32, 0.74), (1, 0.56, 0.47), (1, 0.565, 0.40),
                (1, 0.545, 0.16), (1, 0.53, 0.11), (1, 0.505, 0.06)]
    hind_rad = [(0.11, 0.16), (0.10, 0.13), (0.075, 0.095), (0.045, 0.066), (0.036, 0.056), (0.031, 0.042),
                (0.040, 0.046), (0.034, 0.038)]
    shoulder_y, hip_y, pivot_z = -0.62, 0.45, (1.0, 1.05)
    # tail: short dock, then the long hair falling to the hocks
    tail_pts = [(0, 0.72, 1.16), (0, 0.80, 1.08), (0, 0.84, 0.92), (0, 0.86, 0.70), (0, 0.86, 0.52)]
    tail_rad = [0.04, 0.05, 0.06, 0.055, 0.015]
    mane = (lambda t: (0.04 + 0.07 * math.sin(math.pi * min(1, t * 1.2))) * (1 - 0.7 * t ** 2), 0.06, (0.10, 0.07, 0.05))
    ears = dict(lu.Ungulate.ears, length=0.22, width=0.075)
    lower = (0.04, 0.72)   # AMNH mount: slender legs, elbow ~0.56 of withers
    max_tris = 10000


if __name__ == "__main__":
    Dinohippus().run()
