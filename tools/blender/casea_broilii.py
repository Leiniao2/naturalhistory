"""
Procedural Casea broilii (Early Permian caseid synapsid, ~1.2 m) for map colonies.

A small relative of Cotylorhynchus: a ridiculously small, short-snouted head with a big
nasal opening and an overhanging snout, on a huge, wide barrel of a body (a big gut to
ferment tough plants), short sprawling legs with broad clawed feet and a long tail.
Grey-brown with pale belly. Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/casea_broilii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Casea.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Casea",
    # long, low and lightly built (Casea_BW restoration, FMNH mount, skeleton from above):
    # back ~0.15 of total length high, barrel ~0.23 L wide, tail ~half the length, tiny head
    torso=[
        (-0.44, 0.17, 0.05, 0.05),
        (-0.38, 0.175, 0.10, 0.085),
        (-0.25, 0.18, 0.21, 0.12),
        (-0.05, 0.18, 0.25, 0.13),
        (0.15, 0.175, 0.23, 0.12),
        (0.30, 0.16, 0.14, 0.09),
        (0.42, 0.14, 0.07, 0.062),
        (0.65, 0.11, 0.046, 0.042),
        (0.90, 0.08, 0.030, 0.028),
        (1.12, 0.06, 0.018, 0.017),
        (1.26, 0.045, 0.008, 0.008),
        (1.30, 0.04, 0.0, 0.0),
    ],
    head=[
        (-0.43, 0.19, 0.050, 0.046),
        (-0.49, 0.195, 0.048, 0.044),
        (-0.55, 0.19, 0.038, 0.036),
        (-0.585, 0.18, 0.024, 0.025),
        (-0.595, 0.177, 0.0, 0.0),
    ],
    fore=pt.Limb(y=-0.28, z=0.15, x=0.19, upper=0.11, lower=0.11, sprawl=0.95, r=0.045,
                 foot=(0.045, 0.05, 0.014), toe_len=0.04, toe_r=0.010, claw=1.3),
    hind=pt.Limb(y=0.18, z=0.15, x=0.18, upper=0.12, lower=0.11, sprawl=0.9, r=0.05,
                 foot=(0.048, 0.058, 0.014), toe_len=0.045, toe_r=0.011, claw=1.1),
    eye=(0.036, -0.50, 0.212, 0.013), nostril=(0.02, -0.585, 0.19),
    back=(0.34, 0.31, 0.26), flank=(0.50, 0.46, 0.38), belly=(0.80, 0.74, 0.62), mark=(0.25, 0.22, 0.18),
    pattern="mottle", pattern_freq=9.0, pattern_amount=0.35,
    voxel=0.007, max_tris=9000, drop=0.02,
)

if __name__ == "__main__":
    pt.main(SPEC)
