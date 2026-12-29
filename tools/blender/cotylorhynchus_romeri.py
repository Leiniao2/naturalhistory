"""
Procedural Cotylorhynchus romeri (Early Permian caseid synapsid, ~4 m) for map colonies.

A giant plant-eating caseid: an enormous, broad barrel of a body (room for a huge gut to
ferment tough plants) on short, massive sprawling limbs with big claws on the hands, a
thick tapering tail and an absurdly small head with a short, blunt, overhanging snout and
large nostrils. Dull grey-brown with darker mottling over the back.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cotylorhynchus_romeri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cotylorhynchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Cotylorhynchus",
    torso=[
        (-0.50, 0.33, 0.075, 0.085),
        (-0.42, 0.34, 0.16, 0.15),
        (-0.28, 0.34, 0.28, 0.215),
        (-0.05, 0.345, 0.34, 0.235),
        (0.18, 0.34, 0.31, 0.22),
        (0.34, 0.32, 0.19, 0.165),
        # long tail, about half the total length, thick at the base, its tip on the ground
        # (size-comparison silhouette, Nobu Tamura restoration)
        # relaxed: falls off the hips and trails along the ground, swinging a little to one side
        (0.48, 0.28, 0.12, 0.11),
        (0.65, 0.215, 0.085, 0.08, 0.006),
        (0.85, 0.150, 0.060, 0.056, 0.025),
        (1.05, 0.100, 0.042, 0.040, 0.058),
        (1.22, 0.072, 0.028, 0.027, 0.095),
        (1.36, 0.058, 0.014, 0.014, 0.132),
        (1.42, 0.055, 0.0, 0.0, 0.150),
    ],
    head=[
        (-0.47, 0.37, 0.065, 0.062),
        (-0.55, 0.375, 0.062, 0.058),
        (-0.62, 0.36, 0.048, 0.045),
        (-0.665, 0.345, 0.030, 0.030),
        (-0.68, 0.34, 0.0, 0.0),
    ],
    fore=pt.Limb(y=-0.28, z=0.24, x=0.22, upper=0.15, lower=0.16, sprawl=0.85, r=0.075, muscle=1.2,
                 foot=(0.078, 0.085, 0.026), toe_len=0.068, toe_r=0.017, claw=2.0),  # huge clawed hands
    hind=pt.Limb(y=0.20, z=0.25, x=0.20, upper=0.16, lower=0.17, sprawl=0.8, r=0.085, muscle=1.2,
                 foot=(0.075, 0.090, 0.026), toe_len=0.060, toe_r=0.017, claw=1.5),
    eye=(0.045, -0.565, 0.395, 0.013), nostril=(0.022, -0.655, 0.37),
    back=(0.34, 0.31, 0.27), flank=(0.48, 0.44, 0.37), belly=(0.70, 0.65, 0.55), mark=(0.22, 0.20, 0.17),
    pattern="mottle", pattern_freq=7.0, pattern_amount=0.45,
    drop=0.035,     # a lower, longer barrel: back ~0.26 of total length high
    voxel=0.009, max_tris=11000,
)

if __name__ == "__main__":
    pt.main(SPEC)
