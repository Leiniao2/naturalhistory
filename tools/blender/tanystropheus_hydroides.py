"""
Procedural Tanystropheus hydroides (Middle Triassic archosauromorph, ~5-6 m) for map
colonies (Swim style).

The large species of the giraffe-necked reptile of Monte San Giorgio on the Swiss-Italian
border, about 242 million years ago (split in 2020 from the smaller T. longobardicus). Its stiff neck, built from only 13 enormously long vertebrae, was
longer than its body and tail together; the small head held long, interlocking fangs
for snapping up fish and squid. Studies of its skull (nostrils on top of the snout) and
body suggest it lived in shallow coastal water as an ambush predator. Shown swimming,
limbs trailing. Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py).
Painted brown above with darker cross-bands on the neck and tail and a pale belly
(speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/tanystropheus_hydroides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tanystropheus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.3) / 0.7)
    return 0.08 * s * s


# Proportions from the Spiekman et al. 2020 skeletal of T. hydroides (Commons
# Tanystropheus_hydroides_skeletal, swimming pose): head 0.05 of the length, neck 0.425
# (13 long, rod-like cervicals, thin: 0.022 L deep at the base, 0.01 L behind the head),
# trunk 0.15 (0.054 L deep), tail 0.37 with a deep muscular base. Big hindlimbs, small
# forelimbs; in water the limbs trail down and back along the body.
AXIS = [
    (-1.00, 0.030, 0.006, 0.004),
    (-0.98, 0.031, 0.014, 0.008),
    (-0.95, 0.032, 0.022, 0.011),
    (-0.92, 0.033, 0.028, 0.014),
    (-0.895, 0.031, 0.022, 0.012),
    (-0.86, 0.028, 0.012, 0.011),
    (-0.70, 0.020, 0.014, 0.013),
    (-0.50, 0.012, 0.017, 0.016),
    (-0.30, 0.006, 0.020, 0.019),
    (-0.15, 0.002, 0.027, 0.026),
    (-0.07, 0.000, 0.038, 0.036),
    (0.02, 0.000, 0.052, 0.054),
    (0.10, 0.000, 0.058, 0.064),
    (0.18, 0.000, 0.056, 0.062),
    (0.25, 0.000, 0.046, 0.052),
    (0.34, -0.002, 0.036, 0.046, sway(0.34)),
    (0.50, -0.004, 0.026, 0.031, sway(0.50)),
    (0.70, -0.004, 0.016, 0.017, sway(0.70)),
    (0.88, -0.003, 0.008, 0.008, sway(0.88)),
    (1.00, -0.002, 0.002, 0.002, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.034, -0.02, -0.022), (0.050, 0.03, -0.065), (0.056, 0.08, -0.085), (0.056, 0.105, -0.090)],
               radii=[0.014, 0.011, 0.008, 0.007], toes=5, toe_len=0.026, toe_r=0.0035, toe_spread=40,
               toe_yaw=170, toe_drop=0.0, claws=False)
HIND = tt.Limb(pts=[(0.040, 0.24, -0.020), (0.064, 0.31, -0.075), (0.070, 0.40, -0.105), (0.070, 0.44, -0.112)],
               radii=[0.024, 0.017, 0.012, 0.010], toes=5, toe_len=0.048, toe_r=0.0045, toe_spread=40,
               toe_yaw=175, toe_drop=0.0, claws=False)

SPEC = tt.TetrapodSpec(
    name="Tanystropheus",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0065, max_tris=9000,
    pivot="centre",
    mouth=(-1.0, -0.905, 0.029, 0.030, 0.003),
    teeth=(7, 0.012, 0.003, -0.99, -0.92), lower_teeth=True,
    eyes=(-0.912, 0.041, 0.0065, (0.85, 0.60, 0.15)),
    back=(0.32, 0.24, 0.16), flank=(0.58, 0.46, 0.32), belly=(0.88, 0.82, 0.68),
    pattern=("bands", (0.16, 0.11, 0.07), 34.0, 0.7, -0.88, 1.0),
)

if __name__ == "__main__":
    tt.run(SPEC)
