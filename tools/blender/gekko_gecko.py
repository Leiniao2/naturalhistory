"""
Procedural Tokay gecko (Gekko gecko, living, South and Southeast Asia) for map
colonies. Built with nh_tri_tetrapod.py.

A large, big-eyed, big-headed gecko up to 30 cm long: a short stocky trunk, a
broad flattened head, large nocturnal eyes and a thick tapering tail. Blue-grey
body with scattered rust-orange spots, pale cream belly. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/gekko_gecko.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TokayGecko.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.15) / 0.85)
    return 0.05 * s * s


AXIS = [
    (-1.00, 0.040, 0.016, 0.016),
    (-0.92, 0.044, 0.036, 0.026),
    (-0.82, 0.046, 0.046, 0.030),
    (-0.72, 0.044, 0.038, 0.027),
    (-0.58, 0.046, 0.030, 0.026),
    (-0.34, 0.050, 0.044, 0.038),
    (-0.08, 0.052, 0.050, 0.042),
    (0.10, 0.046, 0.036, 0.032, sway(0.10)),
    (0.40, 0.034, 0.020, 0.018, sway(0.40)),
    (0.72, 0.022, 0.010, 0.009, sway(0.72)),
    (1.00, 0.010, 0.0025, 0.0025, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.030, -0.40, 0.055), (0.075, -0.42, 0.038), (0.085, -0.45, 0.012), (0.085, -0.46, 0.004)],
               radii=[0.016, 0.012, 0.009, 0.006], toes=5, toe_len=0.026, toe_r=0.0045, toe_spread=85,
               toe_yaw=35, stride=14, claw_len=0.005)
HIND = tt.Limb(pts=[(0.040, 0.0, 0.058), (0.090, -0.01, 0.040), (0.100, 0.02, 0.012), (0.100, 0.01, 0.004)],
               radii=[0.018, 0.014, 0.010, 0.006], toes=5, toe_len=0.030, toe_r=0.0048, toe_spread=82,
               toe_yaw=38, stride=-14, claw_len=0.006)

SPEC = tt.TetrapodSpec(
    name="TokayGecko",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0042, max_tris=7500,
    scale_bump=0.0012, scale_freq=60.0,
    eyes=(-0.80, 0.044, 0.018, (0.70, 0.42, 0.08)),
    eye_bulge=0.65,
    nostrils=(-0.97, 0.042),
    back=(0.26, 0.32, 0.33), flank=(0.38, 0.44, 0.44), belly=(0.78, 0.78, 0.68),
    pattern=("spots", (0.62, 0.28, 0.07), 26.0, 0.65),
)

if __name__ == "__main__":
    tt.run(SPEC)
