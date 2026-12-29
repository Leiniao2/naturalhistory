"""
Procedural Thrinaxodon liorhinus (Early Triassic cynodont, ~45 cm) for map colonies.

A small, low-slung, fox-sized relative of mammals from the Karoo of South Africa and
from Antarctica, about 250 million years ago, soon after the end-Permian extinction.
A pointed snout with small incisors, a pair of canines and three-cusped cheek teeth, a
long low body (its ribcage already had a distinct chest and lower back, hinting at a
diaphragm), a fairly short tail and semi-sprawling legs. Fossils curled up in burrows,
one shared with an injured amphibian, show it dug and rested underground. Built with
the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted warm brown with
dark speckles and a pale belly; it may have had whiskers and fur (speculative).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/thrinaxodon_liorhinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Thrinaxodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.15) / 0.6)
    return 0.07 * s * s


# low-slung, semi-sprawling burrower: broad low trunk, short legs with elbows/knees out,
# long low head with a narrow snout, short thick neck, medium tail (Thrinaxodon_BW, USNM skeleton)
AXIS = [
    (-1.00, 0.218, 0.010, 0.010),
    (-0.96, 0.226, 0.034, 0.032),
    (-0.88, 0.240, 0.052, 0.049),
    (-0.78, 0.254, 0.066, 0.060),
    (-0.70, 0.258, 0.078, 0.066),
    (-0.62, 0.252, 0.080, 0.070),
    (-0.52, 0.250, 0.104, 0.088),
    (-0.38, 0.253, 0.130, 0.104),
    (-0.20, 0.255, 0.136, 0.106),
    (-0.02, 0.252, 0.124, 0.098),
    (0.12, 0.244, 0.098, 0.080),
    (0.25, 0.226, 0.060, 0.050),
    (0.40, 0.198, 0.040, 0.036, sway(0.40)),     # the tail sags toward the ground, not held out
    (0.56, 0.160, 0.024, 0.022, sway(0.56)),
    (0.695, 0.118, 0.006, 0.006, sway(0.695)),
]

FORE = tt.Limb(pts=[(0.10, -0.42, 0.20), (0.185, -0.41, 0.125), (0.185, -0.45, 0.040), (0.185, -0.47, 0.012)],
               radii=[0.040, 0.032, 0.024, 0.020], toes=5, toe_len=0.035, toe_r=0.009, toe_spread=65,
               toe_yaw=20, stride=14, claw_len=0.016)
HIND = tt.Limb(pts=[(0.09, 0.10, 0.21), (0.175, 0.05, 0.13), (0.175, 0.13, 0.045), (0.175, 0.10, 0.012)],
               radii=[0.050, 0.036, 0.026, 0.020], toes=5, toe_len=0.040, toe_r=0.010, toe_spread=60,
               toe_yaw=20, stride=-14, claw_len=0.018)

SPEC = tt.TetrapodSpec(
    name="Thrinaxodon",
    axis=AXIS,
    blobs=[((0.09, 0.10, 0.20), (0.055, 0.09, 0.07), 25),
           ((0.058, -0.70, 0.245), (0.035, 0.05, 0.04))],
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=9000,
    scale_bump=0.0010, scale_freq=90.0,
    mouth=(-0.995, -0.74, 0.214, 0.226, 0.004),
    teeth=(4, 0.011, 0.004, -0.985, -0.93),
    eyes=(-0.755, 0.284, 0.0135, (0.35, 0.22, 0.10)),
    nostrils=(-0.985, 0.223),
    back=(0.36, 0.24, 0.15), flank=(0.60, 0.44, 0.30), belly=(0.88, 0.80, 0.66),
    pattern=("spots", (0.20, 0.13, 0.08), 16.0, 0.5),
    pattern2=("stripe", (0.26, 0.17, 0.10), 0.95, 0.10, 0.8),
)

if __name__ == "__main__":
    tt.run(SPEC)
