"""
Procedural Archegosaurus decheni (Early Permian archegosaurid temnospondyl, ~1.5 m) for map colonies.

A gharial-like amphibian of the great lakes of the Saar-Nahe basin in Germany: a long,
narrow, flat snout lined with sharp teeth, a low, eel-like body, small limbs held back
while swimming and a long, deep, finned tail. Muddy olive-brown with darker spots and the
faint lines of the lateral-line canals on the head. Built with nh_per_tetra.
Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/archegosaurus_decheni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archegosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Archegosaurus",
    # trunk an oval tube (deeper than wide at the tail), tail laterally compressed with a fin
    torso=[
        (-0.38, 0.0, 0.085, 0.056),
        (-0.30, 0.0, 0.112, 0.072),
        (-0.12, 0.0, 0.122, 0.082),
        (0.06, 0.0, 0.112, 0.080),
        (0.20, 0.0, 0.082, 0.072),
        (0.38, 0.0, 0.042, 0.072),
        (0.62, 0.0, 0.022, 0.064),
        (0.82, 0.0, 0.010, 0.040),
        (0.92, 0.0, 0.0, 0.0),
    ],
    # skull ~0.2 of total length (28 cm in a ~1.5 m adult, Witzmann 2006): a flat triangle,
    # broad at the back and tapering evenly into the long, narrow snout (no step)
    head=[
        (-0.36, 0.012, 0.106, 0.044),
        (-0.42, 0.010, 0.090, 0.037),
        (-0.50, 0.005, 0.064, 0.028),
        (-0.58, 0.000, 0.043, 0.021),
        (-0.65, -0.003, 0.030, 0.017),
        (-0.675, -0.004, 0.018, 0.012),
        (-0.685, -0.004, 0.0, 0.0),
    ],
    head_power=2.6,
    teeth=[(-0.675, -0.40, 20, 0.011, 0.0030, True)],
    fore=pt.Limb(y=-0.25, z=-0.02, x=0.10, upper=0.07, lower=0.065, sprawl=1.0, r=0.022, grounded=False,
                 foot=(0.022, 0.027, 0.007), toe_len=0.022, toe_r=0.005, claw=0.0, toes=4),
    hind=pt.Limb(y=0.16, z=-0.02, x=0.07, upper=0.085, lower=0.08, sprawl=1.0, r=0.027, grounded=False,
                 foot=(0.025, 0.034, 0.007), toe_len=0.028, toe_r=0.0055, claw=0.0),
    eye=(0.036, -0.46, 0.040, 0.010), nostril=(0.012, -0.665, 0.006),
    eye_col=(0.52, 0.44, 0.22), brow=0.5, eye_sink=0.6,   # orbits on the skull roof, under a bony rim
    back=(0.30, 0.25, 0.16), flank=(0.46, 0.40, 0.26), belly=(0.78, 0.70, 0.48), mark=(0.14, 0.11, 0.07),
    pattern="spots", pattern_freq=16.0, pattern_amount=0.7,
    pivot="centre", voxel=0.0055, max_tris=9000,
)

if __name__ == "__main__":
    pt.main(SPEC)
