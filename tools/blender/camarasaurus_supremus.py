"""
Procedural Camarasaurus supremus (Late Jurassic, Kimmeridgian-Tithonian, Morrison
Formation, western USA) for map colonies.

The commonest Morrison sauropod and C. supremus its largest species: 18 m and 24 t (Paul
2024) to 23 m and 42 t (Foster 2020); Bivens' 2022 skeletal is 17.1 m along the centra. A
short, deep trunk, slightly taller at the shoulders than at the hips (humerus ~77 % of the
femur), a thick neck of 12 vertebrae raised at about 45-55 degrees and bending forward at
the head, a large, short, boxy skull with an arched forehead over the enlarged nostrils and
spoon-shaped teeth, and a tail that tapers to a thin end near the ground. Pillar legs: one
big thumb claw on the hands, three outward claws on the feet. Grey-brown with a paler belly
and faint darker bands (colour unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/camarasaurus_supremus.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/camarasaurus_supremus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Camarasaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sauropod as sp  # noqa: E402

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (1.25, 0.08, 0.0, 0.0, 0.0),
    (1.16, 0.11, 0.005, 0.005, 0.005),
    (1.02, 0.17, 0.012, 0.013, 0.013),
    (0.88, 0.24, 0.022, 0.025, 0.025),
    (0.74, 0.31, 0.036, 0.042, 0.044),
    (0.60, 0.38, 0.056, 0.060, 0.066),
    (0.450, 0.430, 0.085, 0.080, 0.090),   # tail base
    (0.330, 0.460, 0.160, 0.090, 0.130),   # hips
    (0.220, 0.470, 0.170, 0.110, 0.180),
    (0.100, 0.480, 0.180, 0.130, 0.200),   # short, deep trunk
    (0.000, 0.500, 0.170, 0.145, 0.200),   # shoulders, a little above the hips
    (-0.100, 0.530, 0.140, 0.120, 0.160),
    (-0.170, 0.580, 0.110, 0.095, 0.120),  # neck base
    (-0.242, 0.664, 0.088, 0.075, 0.095),
    (-0.302, 0.748, 0.074, 0.064, 0.080),
    (-0.362, 0.820, 0.064, 0.056, 0.068),
    (-0.422, 0.880, 0.056, 0.050, 0.060),
    (-0.482, 0.922, 0.050, 0.046, 0.054),
    (-0.530, 0.940, 0.046, 0.044, 0.050),  # back of the skull
]

# a large, short, deep, boxy skull with a blunt rounded snout
HEAD = [
    (0.0, 0.0, 0.026, 0.030, 0.030),
    (-0.016, 0.004, 0.028, 0.034, 0.030),
    (-0.034, 0.004, 0.027, 0.030, 0.028),
    (-0.050, -0.002, 0.025, 0.022, 0.026),
    (-0.062, -0.004, 0.022, 0.016, 0.020),
    (-0.068, -0.005, 0.015, 0.010, 0.013),
    (-0.070, -0.005, 0.0, 0.0, 0.0),
]


def make():
    return sp.Spec(
        name="Camarasaurus", spine=SPINE, head=HEAD, head_pitch=35,
        head_extras=[(-0.032, 0.030, 0.018, 0.018, 0.015, -20),   # the arched forehead over the nostrils
                     (-0.022, -0.028, 0.024, 0.030, 0.016, 0)],   # deep lower jaw
        hind=sp.Leg(0.105, 0.30, [(0.0, 0.50, 0.100), (-0.02, 0.39, 0.085), (-0.035, 0.27, 0.066), (-0.02, 0.165, 0.053),
                                 (0.0, 0.075, 0.049), (-0.02, 0.02, 0.055)],
                    muscle=(-0.02, 0.0, 0.43, 0.045, 0.12, 0.12)),
        fore=sp.Leg(0.105, 0.02, [(0.0, 0.55, 0.090), (0.01, 0.44, 0.077), (0.02, 0.32, 0.063), (0.01, 0.19, 0.052),
                                 (0.0, 0.085, 0.047), (-0.005, 0.02, 0.051)],
                    front=True, muscle=(-0.02, 0.0, 0.50, 0.042, 0.11, 0.13)),
        stride=0.04, thumb_claw=True, claw_len=0.045,
        eye=(0.30, 0.88, 0.30, 0.0060), nostril=(0.44, 0.40, 1.30, 0.0065),
        neck_base_y=-0.17, tubercle=0.0012, pebble=0.0009, mouth_groove=0.0025,
        back=(0.38, 0.34, 0.28), flank=(0.56, 0.50, 0.40), belly=(0.84, 0.78, 0.66), band=(0.28, 0.24, 0.20),
        band_freq=18.0, band_amt=0.45, mottle=0.25,
        voxel=0.0045, max_tris=18000,
    )


if __name__ == "__main__":
    sp.run(make, "Camarasaurus")
