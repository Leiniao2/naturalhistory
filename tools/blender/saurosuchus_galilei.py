"""
Procedural Saurosuchus galilei (Late Triassic loricatan pseudosuchian, ~6.5 m) for map
colonies.

The top predator of the Ischigualasto Formation of Argentina, about 231 million years
ago: a long, heavy, four-legged crocodile-line archosaur with its legs held erect under
the body, a huge, deep, narrow skull (about a sixth of its length) armed with big
serrated teeth, a short thick neck, a long body and long heavy tail, and two rows of
bony scutes down the back. Lower and longer than its relative Postosuchus. Built with
the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted dark slate-olive with
pale yellowish cross-bands and a cream belly (speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/saurosuchus_galilei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Saurosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.10 * s * s


# Proportions from the LiterallyMiguel skeletal (Commons Saurosuchus_composite_wikipedia,
# side) and the specimen guide: skull 0.135 of the length, glenoid at 0.23 L, acetabulum at
# 0.44 L, tail 0.54 L; back highest over the hips at 0.23 L, hip joint 0.16 L, trunk depth
# 0.13 L, belly 0.087 L above the ground; deep narrow skull held a little below the back.
AXIS = [
    (-1.00, 0.302, 0.024, 0.050),
    (-0.965, 0.310, 0.032, 0.062),
    (-0.90, 0.318, 0.038, 0.072),
    (-0.82, 0.326, 0.048, 0.086),
    (-0.75, 0.330, 0.062, 0.096),
    (-0.68, 0.340, 0.060, 0.078),
    (-0.60, 0.334, 0.072, 0.086),
    (-0.52, 0.315, 0.102, 0.120),
    (-0.40, 0.310, 0.124, 0.138),
    (-0.26, 0.315, 0.132, 0.142),
    (-0.12, 0.330, 0.118, 0.128),
    (0.02, 0.350, 0.088, 0.095),
    (0.20, 0.350, 0.066, 0.074, sway(0.20)),
    (0.40, 0.320, 0.049, 0.056, sway(0.40)),
    (0.60, 0.265, 0.033, 0.040, sway(0.60)),
    (0.80, 0.185, 0.018, 0.023, sway(0.80)),
    (1.00, 0.110, 0.003, 0.003, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.09, -0.54, 0.30), (0.122, -0.51, 0.17), (0.116, -0.56, 0.055), (0.116, -0.58, 0.016)],
               radii=[0.055, 0.042, 0.031, 0.026], toes=5, toe_len=0.04, toe_r=0.011, toe_spread=60,
               stride=12, claw_len=0.018)
HIND = tt.Limb(pts=[(0.10, -0.12, 0.32), (0.132, -0.17, 0.19), (0.126, -0.08, 0.06), (0.126, -0.12, 0.016)],
               radii=[0.070, 0.050, 0.035, 0.028], toes=4, toe_len=0.06, toe_r=0.013, toe_spread=50,
               stride=-12, claw_len=0.02)

SPEC = tt.TetrapodSpec(
    name="Saurosuchus",
    axis=AXIS,
    blobs=[((0.095, -0.10, 0.30), (0.07, 0.13, 0.11), 25),
           ((0.0, -0.86, 0.272), (0.042, 0.15, 0.03), 4),
           ((0.05, -0.62, 0.37), (0.04, 0.06, 0.06))],
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=12500,
    mouth=(-1.0, -0.75, 0.288, 0.300, 0.006),
    teeth=(11, 0.036, 0.008, -0.985, -0.78), lower_teeth=True,
    eyes=(-0.80, 0.378, 0.0135, (0.85, 0.65, 0.15)),
    nostrils=(-0.975, 0.35),
    plates=[dict(xs=(0.028, -0.028), y0=-0.64, y1=0.95, step=0.055, size=0.025, taper=0.6, shrink=0.4,
                 follow=sway, col=(0.17, 0.18, 0.13), keel_col=(0.30, 0.30, 0.22), wide=1.1)],
    back=(0.22, 0.24, 0.18), flank=(0.42, 0.42, 0.32), belly=(0.82, 0.78, 0.60),
    pattern=("bands", (0.72, 0.66, 0.42), 20.0, 0.55, -0.55, 1.0),
)

if __name__ == "__main__":
    tt.run(SPEC)
