"""
Procedural Chamaeleo caroliquarti (Early Miocene, ~20 Ma, Dolnice, Czech Republic
and Wintershof-West, Bavaria) for map colonies. Built with nh_tri_tetrapod.py.

One of the oldest fossil chameleons, known mainly from a skull impression; body
size and colour are conjectural, modelled here on small living Chamaeleo species:
a laterally flattened, deep-bodied lizard about 20 cm long with a short bony
casque on the head, turret-like eyes and a tail that curls under at rest. Muted
olive-green with faint pale mottling, since its true colours are unknown.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/chamaeleo_caroliquarti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DolniceChameleon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.10) / 0.90)
    return 0.26 * s * s


# laterally flattened (half-height > half-width), deep-bodied, high-backed: a chameleon silhouette
AXIS = [
    (-1.00, 0.042, 0.012, 0.018),
    (-0.92, 0.050, 0.020, 0.030),
    (-0.84, 0.054, 0.024, 0.036),
    (-0.72, 0.052, 0.019, 0.032),
    (-0.56, 0.054, 0.016, 0.034),
    (-0.30, 0.062, 0.026, 0.056),
    (-0.04, 0.068, 0.030, 0.064),
    (0.18, 0.060, 0.022, 0.050, sway(0.18)),
    (0.42, 0.044, 0.012, 0.030, sway(0.42)),
    (0.70, 0.030, 0.006, 0.014, sway(0.70)),
    (1.00, 0.016, 0.0025, 0.0025, sway(1.00)),
]

# a small bony casque rising from the back of the head, clear of the head's own dome
CASQUE = [
    (-0.86, 0.062, 0.004, 0.010),
    (-0.78, 0.100, 0.007, 0.016),
    (-0.70, 0.110, 0.007, 0.015),
    (-0.62, 0.080, 0.005, 0.011),
]

FORE = tt.Limb(pts=[(0.014, -0.40, 0.050), (0.040, -0.42, 0.034), (0.046, -0.45, 0.010), (0.046, -0.46, 0.004)],
               radii=[0.010, 0.0075, 0.0055, 0.004], toes=4, toe_len=0.020, toe_r=0.0032, toe_spread=120,
               toe_yaw=30, stride=14, claw_len=0.005)
HIND = tt.Limb(pts=[(0.018, 0.0, 0.056), (0.046, -0.01, 0.038), (0.054, 0.02, 0.011), (0.054, 0.01, 0.004)],
               radii=[0.011, 0.0085, 0.006, 0.0042], toes=4, toe_len=0.023, toe_r=0.0034, toe_spread=115,
               toe_yaw=34, stride=-14, claw_len=0.005)

SPEC = tt.TetrapodSpec(
    name="DolniceChameleon",
    axis=AXIS,
    lofts=[(CASQUE, 2.2)],
    limbs=[FORE, HIND],
    voxel=0.0030, max_tris=7500,
    scale_bump=0.0009, scale_freq=70.0,
    eyes=(-0.78, 0.056, 0.014, (0.65, 0.60, 0.20)),
    eye_bulge=0.78,
    back=(0.14, 0.30, 0.10), flank=(0.22, 0.40, 0.15), belly=(0.55, 0.58, 0.30),
    pattern=("spots", (0.45, 0.48, 0.22), 40.0, 0.3),
)

if __name__ == "__main__":
    tt.run(SPEC)
