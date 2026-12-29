"""
Procedural Remingtonocetus harudiensis (Middle Eocene, ~45-43.5 Ma, India and
Pakistan) for map colonies: a long-snouted, crocodile-like early whale.

Built in metres to the dossier (tools/dossiers/animals/remingtonocetus_harudiensis.md):
~3 m long (game sizeCm), 198-576 kg (Wikipedia). A slender, hydrodynamic head
with a very long narrow rostrum (about a quarter of the body length), small
eyes high on the sides of a narrow cranium (remingtonocetids had small eyes
and relied on hearing), nostrils near the snout tip; a slender, whale-like
body; four usable limbs, the hind legs probably not weight-bearing but with
powerful hip extensors - a foot-powered swimmer with big webbed feet; a long
tail (fused sacrum, no tail-powered swimming, no fluke). Smooth, countershaded
brown-grey skin (inferred).

Shares build_archaeocete from maiacetus_inuus.py. Faces -Y, pivot at the
body centre (Swim).

Usage:
  blender --background --python tools/blender/remingtonocetus_harudiensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RemingtonocetusHarudiensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maiacetus_inuus as m  # noqa: E402

P = dict(
    rows=[
        (0.00, 0.010, -0.022, 0.016),
        (0.06, 0.020, -0.032, 0.022),
        (0.20, 0.028, -0.040, 0.026),
        (0.36, 0.036, -0.048, 0.031),
        (0.50, 0.050, -0.060, 0.042),
        (0.60, 0.075, -0.075, 0.070),
        (0.68, 0.090, -0.090, 0.088),
        (0.76, 0.095, -0.100, 0.088),
        (0.84, 0.100, -0.105, 0.085),
        (0.96, 0.135, -0.145, 0.120),
        (1.15, 0.165, -0.180, 0.150),
        (1.35, 0.172, -0.185, 0.158),
        (1.55, 0.162, -0.168, 0.150),
        (1.72, 0.140, -0.140, 0.132),
        (1.88, 0.110, -0.105, 0.102),
        (2.08, 0.080, -0.074, 0.074),
        (2.30, 0.056, -0.050, 0.052),
        (2.55, 0.035, -0.031, 0.033),
        (2.80, 0.018, -0.016, 0.017),
        (3.00, 0.004, -0.004, 0.004),
    ],
    jaw=(0.30, 0.80),
    fore=(1.08, 0.40, 0.038), hand_w=0.10,
    hind=(1.70, 0.48, 0.05, 0.40, 0.20),
    eye=(0.64, 0.014), nostril=0.08,
    mouth=(0.015, 0.66), teeth=12, tooth=0.015, lip=0.33,
    back=(0.33, 0.29, 0.23), belly=(0.74, 0.70, 0.62),
    voxel=0.0095, max_tris=11500,
)

if __name__ == "__main__":
    m.run("RemingtonocetusHarudiensis", P)
