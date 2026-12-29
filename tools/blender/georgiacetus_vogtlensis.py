"""
Procedural Georgiacetus vogtlensis (Middle Eocene, ~40-43 Ma, Georgia/Alabama,
USA) for map colonies: a large, more aquatic protocetid whale.

Built in metres to the dossier (tools/dossiers/animals/georgiacetus_vogtlensis.md):
~4 m long (game sizeCm; estimates 3-6 m), skull >0.76 m long, 0.30 m wide and
~0.6 m deep with the jaws (Wikipedia). A big, deep head with a long toothed
snout and high-set eyes; a thick neck; a long, heavy, streamlined body; large
hip sockets but a pelvis not fused to the spine - hind legs it could not walk
on, used with an undulating trunk to swim; a long, thick tail without a fluke
or a flattened end (Hulbert et al. 1998). Small webbed forelimbs, moderate
webbed hind feet. Smooth, countershaded grey skin (inferred).

Shares build_archaeocete from maiacetus_inuus.py. Faces -Y, pivot at the
body centre (Swim).

Usage:
  blender --background --python tools/blender/georgiacetus_vogtlensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GeorgiacetusVogtlensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maiacetus_inuus as m  # noqa: E402

P = dict(
    rows=[
        (0.00, 0.016, -0.040, 0.026),
        (0.07, 0.040, -0.062, 0.042),
        (0.22, 0.062, -0.085, 0.056),
        (0.40, 0.095, -0.110, 0.076),
        (0.55, 0.140, -0.140, 0.125),
        (0.68, 0.170, -0.175, 0.160),
        (0.78, 0.180, -0.200, 0.160),
        (0.90, 0.190, -0.215, 0.150),
        (1.06, 0.245, -0.265, 0.205),
        (1.35, 0.300, -0.330, 0.260),
        (1.70, 0.315, -0.340, 0.272),
        (2.05, 0.300, -0.315, 0.262),
        (2.35, 0.255, -0.255, 0.228),
        (2.60, 0.200, -0.192, 0.180),
        (2.90, 0.145, -0.135, 0.130),
        (3.20, 0.100, -0.092, 0.090),
        (3.50, 0.062, -0.056, 0.057),
        (3.78, 0.030, -0.026, 0.028),
        (4.00, 0.007, -0.007, 0.007),
    ],
    jaw=(0.35, 0.82),
    fore=(1.30, 0.48, 0.06), hand_w=0.15,
    hind=(2.22, 0.50, 0.065, 0.46, 0.25),
    eye=(0.66, 0.030), nostril=0.22,
    mouth=(0.02, 0.66), teeth=10, tooth=0.028, lip=0.35,
    back=(0.26, 0.28, 0.31), belly=(0.74, 0.73, 0.70),
    voxel=0.013, max_tris=12000,
)

if __name__ == "__main__":
    m.run("GeorgiacetusVogtlensis", P)
