"""
Procedural Suminia getmanovi (Late Permian anomodont, ~50 cm) for map colonies.

The oldest known tree-climbing vertebrate (Kotel'nich, Russia, ~260 Ma): a small plant eater
with a short, deep, blunt anomodont head (skull 5.8 cm, ~12% of the length) with big orbits
and leaf-shaped chopping teeth, a slightly elongated neck, a slim trunk, long limbs whose
hands and feet are ~40% of the limb with long curved fingers and a divergent first digit,
and a very long, potentially prehensile tail (at least 120% of the precaudal length;
Fröbisch & Reisz 2009). Modelled walking, tail tip curled sideways. Olive-brown above with
a paler belly and dark speckles (inferred).
Built with the shared tetrapod recipe (nh_tri_tetrapod.py). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/suminia_getmanovi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Suminia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def curl(y):
    """Sideways (x) offset of the tail: a gentle sway that hooks round at the tip."""
    s = max(0.0, (y - 0.20) / 0.80)
    return 0.05 * s * s + 0.24 * max(0.0, (y - 0.70) / 0.30) ** 2.2


# (y, z, half-width, half-height[, x]) snout -> tail tip. Skull ~12%, neck ~6%,
# trunk ~32%, tail ~50% of total length (Fröbisch & Reisz 2009 fig. 2; Suminia.jpg).
AXIS = [
    (-1.00, 0.300, 0.020, 0.022),
    (-0.975, 0.304, 0.042, 0.048),
    (-0.93, 0.312, 0.058, 0.066),
    (-0.86, 0.322, 0.070, 0.078),
    (-0.80, 0.322, 0.074, 0.078),
    (-0.75, 0.310, 0.056, 0.060),
    (-0.68, 0.292, 0.060, 0.064),
    (-0.60, 0.282, 0.094, 0.094),
    (-0.46, 0.280, 0.120, 0.114),
    (-0.30, 0.278, 0.124, 0.114),
    (-0.14, 0.272, 0.110, 0.100),
    (-0.04, 0.258, 0.074, 0.068),
    (0.08, 0.236, 0.048, 0.048, curl(0.08)),
    (0.24, 0.200, 0.034, 0.036, curl(0.24)),
    (0.42, 0.160, 0.026, 0.028, curl(0.42)),
    (0.60, 0.120, 0.020, 0.021, curl(0.60)),
    (0.76, 0.080, 0.015, 0.016, curl(0.76)),
    (0.88, 0.052, 0.011, 0.012, curl(0.88)),
    (0.96, 0.040, 0.007, 0.008, curl(0.96)),
    (1.00, 0.036, 0.002, 0.002, curl(1.00)),
]

FORE = tt.Limb(pts=[(0.085, -0.55, 0.23), (0.175, -0.51, 0.15), (0.180, -0.59, 0.040), (0.185, -0.61, 0.012)],
               radii=[0.036, 0.026, 0.019, 0.017], toes=5, toe_len=0.075, toe_r=0.0075, toe_spread=95,
               toe_yaw=15, stride=10, claw_len=0.016, toe_drop=0.010)
HIND = tt.Limb(pts=[(0.075, -0.08, 0.23), (0.170, -0.15, 0.16), (0.180, -0.05, 0.040), (0.185, -0.07, 0.012)],
               radii=[0.044, 0.030, 0.021, 0.018], toes=5, toe_len=0.080, toe_r=0.008, toe_spread=95,
               toe_yaw=20, stride=-10, claw_len=0.016, toe_drop=0.010)

SPEC = tt.TetrapodSpec(
    name="Suminia",
    axis=AXIS,
    blobs=[((0.075, -0.08, 0.22), (0.048, 0.075, 0.060), 25)],
    limbs=[FORE, HIND],
    voxel=0.008, max_tris=9500,
    scale_bump=0.0010, scale_freq=90.0,
    mouth=(-0.995, -0.86, 0.288, 0.294, 0.004),
    teeth=(5, 0.009, 0.004, -0.985, -0.93),
    eyes=(-0.875, 0.338, 0.019, (0.36, 0.24, 0.10)),
    nostrils=(-0.99, 0.312),
    back=(0.26, 0.24, 0.13), flank=(0.44, 0.40, 0.24), belly=(0.80, 0.76, 0.58),
    pattern=("spots", (0.16, 0.15, 0.08), 26.0, 0.5),
)

if __name__ == "__main__":
    tt.run(SPEC)
