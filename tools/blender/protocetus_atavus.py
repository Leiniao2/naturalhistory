"""
Procedural Protocetus atavus (Middle Eocene, Lutetian ~45-43.5 Ma, Mokattam Fm.,
Egypt) for map colonies: a streamlined protocetid whale.

Built in metres to the dossier (tools/dossiers/animals/protocetus_atavus.md):
2.5 m long with a 0.6 m head (Wikipedia). Known from a cranium, vertebrae and
ribs, so the body follows its relatives Maiacetus and Rodhocetus: the skull
seen from above is a long triangle - a narrow toothed snout widening to broad
supraorbital shields, the eyes set high on the sides; nostrils a little back
on the snout; a thick neck; a more streamlined, seal-like body than
Maiacetus; a long round tail without a fluke; small webbed forelimbs and
webbed hind feet, smaller than Maiacetus' (inferred, protocetid; "likely
possessed hind limbs and webbed toes"). Countershaded smooth skin (inferred).

Shares build_archaeocete from maiacetus_inuus.py. Faces -Y, pivot at the
body centre (Swim).

Usage:
  blender --background --python tools/blender/protocetus_atavus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtocetusAtavus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maiacetus_inuus as m  # noqa: E402

P = dict(
    rows=[
        (0.00, 0.010, -0.026, 0.017),
        (0.05, 0.026, -0.040, 0.028),
        (0.17, 0.040, -0.052, 0.034),
        (0.31, 0.060, -0.066, 0.048),
        (0.42, 0.086, -0.080, 0.088),
        (0.51, 0.104, -0.098, 0.135),
        (0.59, 0.110, -0.112, 0.132),
        (0.66, 0.110, -0.116, 0.100),
        (0.76, 0.140, -0.150, 0.125),
        (0.92, 0.170, -0.185, 0.155),
        (1.10, 0.180, -0.192, 0.165),
        (1.28, 0.172, -0.178, 0.158),
        (1.45, 0.150, -0.148, 0.138),
        (1.60, 0.118, -0.112, 0.108),
        (1.78, 0.085, -0.078, 0.078),
        (1.96, 0.060, -0.055, 0.055),
        (2.14, 0.040, -0.036, 0.037),
        (2.34, 0.022, -0.019, 0.020),
        (2.50, 0.005, -0.005, 0.005),
    ],
    jaw=(0.24, 0.60),
    fore=(0.92, 0.32, 0.038), hand_w=0.10,
    hind=(1.44, 0.36, 0.045, 0.32, 0.17),
    eye=(0.47, 0.021), nostril=0.16,
    mouth=(0.015, 0.47), teeth=9, tooth=0.017, lip=0.35,
    back=(0.26, 0.27, 0.29), belly=(0.76, 0.75, 0.70),
    voxel=0.0085, max_tris=11000,
)

if __name__ == "__main__":
    m.run("ProtocetusAtavus", P)
