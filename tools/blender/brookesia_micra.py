"""
Procedural Brookesia micra, the Nosy Hara leaf chameleon (living, Nosy Hara
islet, northern Madagascar) for map colonies. Built with nh_tri_tetrapod.py.

One of the smallest reptiles on Earth: an adult male barely 22 mm from snout to
tail tip. Unlike its larger, showier relatives it has almost no chameleon
ornament: no casque, no crest, a tail shorter than its body rather than the
long prehensile tail of bigger chameleons, and a plain mottled brown,
leaf-litter body. Still shows the family's turret-like eyes and a deep,
laterally flattened body. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/brookesia_micra.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BrookesiaMicra.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402

# a plain, deep-bodied, short-tailed micro-chameleon: no casque, no crest. Unlike most
# lizards (and most chameleons) the tail is shorter than the snout-vent length, so the
# axis ends well short of y=1 instead of tapering gradually all the way out.
AXIS = [
    (-0.90, 0.040, 0.014, 0.018),
    (-0.80, 0.046, 0.022, 0.030),
    (-0.70, 0.048, 0.024, 0.034),
    (-0.56, 0.046, 0.018, 0.030),
    (-0.36, 0.048, 0.022, 0.044),
    (-0.08, 0.052, 0.026, 0.054),
    (0.18, 0.048, 0.020, 0.044),     # vent
    (0.36, 0.040, 0.013, 0.026),
    (0.54, 0.030, 0.008, 0.014),
    (0.70, 0.022, 0.0045, 0.007),
    (0.85, 0.016, 0.0025, 0.0025),   # short, blunt-ish tail tip
]

FORE = tt.Limb(pts=[(0.014, -0.38, 0.045), (0.036, -0.40, 0.030), (0.041, -0.43, 0.009), (0.041, -0.44, 0.004)],
               radii=[0.0085, 0.0065, 0.0048, 0.0035], toes=4, toe_len=0.016, toe_r=0.0026, toe_spread=120,
               toe_yaw=30, stride=14, claw_len=0.004)
HIND = tt.Limb(pts=[(0.017, 0.0, 0.050), (0.040, -0.01, 0.034), (0.047, 0.02, 0.009), (0.047, 0.01, 0.004)],
               radii=[0.0095, 0.0075, 0.0052, 0.0036], toes=4, toe_len=0.018, toe_r=0.0028, toe_spread=115,
               toe_yaw=34, stride=-14, claw_len=0.004)

SPEC = tt.TetrapodSpec(
    name="BrookesiaMicra",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0022, max_tris=5500,
    scale_bump=0.0007, scale_freq=80.0,
    eyes=(-0.74, 0.048, 0.012, (0.42, 0.34, 0.16)),
    eye_bulge=0.78,
    back=(0.30, 0.24, 0.14), flank=(0.40, 0.33, 0.20), belly=(0.58, 0.50, 0.34),
    pattern=("mottle", (0.20, 0.16, 0.09), 65.0, 0.35),
)

if __name__ == "__main__":
    tt.run(SPEC)
