"""
Procedural Protorosaurus speneri (Late Permian archosauromorph, ~1.8 m) for map colonies.

One of the first fossil reptiles ever described (1710) and an early relative of the line
leading to crocodiles and dinosaurs: a lizard-like body with a long, slender neck, a small,
pointed head with sharp teeth, long legs (longer hind legs) and a very long tail.
Grey-olive with dark cross-bands. Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/protorosaurus_speneri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Protorosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Protorosaurus",
    # long, slender neck (seven elongate cervicals, ~0.17 of length) rising to a small head;
    # trunk ~0.22, tail ~0.5 (skeletal after WMsN P 47361, Gottmann-Quesada & Sander 2009)
    torso=[
        (-0.70, 0.400, 0.022, 0.024),
        (-0.62, 0.380, 0.024, 0.027),
        (-0.52, 0.335, 0.030, 0.034),
        (-0.42, 0.300, 0.042, 0.046),
        (-0.32, 0.262, 0.066, 0.064),
        (-0.18, 0.250, 0.088, 0.076),
        (-0.02, 0.248, 0.088, 0.074),
        (0.12, 0.242, 0.072, 0.066),
        (0.24, 0.215, 0.050, 0.048),
        (0.45, 0.160, 0.032, 0.032),
        (0.75, 0.075, 0.015, 0.015),
        (1.00, 0.040, 0.006, 0.006),
        (1.05, 0.035, 0.0, 0.0),
    ],
    # skull small (~0.07 of length), long and shallow with a long, pointed snout
    head=[
        (-0.69, 0.402, 0.024, 0.026),
        (-0.735, 0.406, 0.024, 0.025),
        (-0.78, 0.398, 0.017, 0.018),
        (-0.82, 0.389, 0.010, 0.011),
        (-0.84, 0.385, 0.0, 0.0),
    ],
    jaw=[
        (-0.70, 0.381, 0.020, 0.009),
        (-0.80, 0.378, 0.011, 0.006),
        (-0.835, 0.380, 0.0, 0.0),
    ],
    teeth=[(-0.832, -0.735, 9, 0.006, 0.0018, True)],
    # long legs held fairly upright, hind legs longer
    fore=pt.Limb(y=-0.25, z=0.225, x=0.07, upper=0.135, lower=0.13, sprawl=0.55, r=0.026,
                 foot=(0.022, 0.032, 0.009), toe_len=0.034, toe_r=0.0055),
    hind=pt.Limb(y=0.13, z=0.225, x=0.07, upper=0.175, lower=0.17, sprawl=0.5, r=0.034,
                 foot=(0.026, 0.045, 0.009), toe_len=0.048, toe_r=0.0065),
    eye=(0.021, -0.745, 0.412, 0.0095), nostril=(0.007, -0.828, 0.391),
    back=(0.34, 0.35, 0.28), flank=(0.50, 0.50, 0.40), belly=(0.80, 0.78, 0.66), mark=(0.15, 0.15, 0.12),
    pattern="bands", pattern_freq=30.0, pattern_amount=0.65,
    voxel=0.0055, max_tris=10000, drop=0.03,
)

if __name__ == "__main__":
    pt.main(SPEC)
