"""
Procedural Bellairsia gracilis (Middle Jurassic, ~166 Ma, Isle of Skye, Scotland)
for map colonies. Built with nh_tri_tetrapod.py.

A tiny, lizard-like stem-squamate only about 6 cm long, known from an exceptionally
complete skeleton missing only the snout and tail tip. A small, simple generalist
body plan: short limbs, a slim trunk and a long whip-like tail, close to the base
of the squamate family tree. Colour (unknown): a plain mottled brown-olive, paler
below, like many small leaf-litter lizards.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bellairsia_gracilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bellairsia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.1) / 0.9)
    return 0.06 * s * s


AXIS = [
    (-1.00, 0.030, 0.010, 0.012),
    (-0.94, 0.034, 0.022, 0.020),
    (-0.86, 0.038, 0.032, 0.026),
    (-0.76, 0.040, 0.026, 0.022),
    (-0.60, 0.042, 0.020, 0.019),
    (-0.38, 0.046, 0.034, 0.030),
    (-0.12, 0.050, 0.042, 0.036),
    (0.05, 0.044, 0.030, 0.026, sway(0.05)),
    (0.35, 0.030, 0.014, 0.012, sway(0.35)),
    (0.68, 0.018, 0.006, 0.005, sway(0.68)),
    (1.00, 0.006, 0.0015, 0.0015, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.018, -0.42, 0.045), (0.05, -0.43, 0.030), (0.058, -0.46, 0.010), (0.058, -0.47, 0.004)],
               radii=[0.011, 0.008, 0.006, 0.004], toes=5, toe_len=0.018, toe_r=0.0028, toe_spread=65,
               toe_yaw=18, stride=12, claw_len=0.006)
HIND = tt.Limb(pts=[(0.026, 0.0, 0.050), (0.062, -0.01, 0.034), (0.072, 0.02, 0.011), (0.072, 0.01, 0.004)],
               radii=[0.013, 0.010, 0.007, 0.0045], toes=5, toe_len=0.022, toe_r=0.003, toe_spread=62,
               toe_yaw=22, stride=-12, claw_len=0.007)

SPEC = tt.TetrapodSpec(
    name="Bellairsia",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0028, max_tris=6000,
    scale_bump=0.0009, scale_freq=90.0,
    eyes=(-0.84, 0.040, 0.0075, (0.30, 0.22, 0.10)),
    nostrils=(-0.97, 0.034),
    back=(0.26, 0.23, 0.14), flank=(0.40, 0.36, 0.22), belly=(0.70, 0.66, 0.50),
    pattern=("spots", (0.17, 0.14, 0.08), 55.0, 0.4),
)

if __name__ == "__main__":
    tt.run(SPEC)
