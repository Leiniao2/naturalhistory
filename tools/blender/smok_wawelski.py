"""
Procedural Smok wawelski (Late Triassic loricatan archosaur, ~5.5 m) for map colonies.

The top predator of the Lisowice site in southern Poland, about 205 million years ago,
named after the Wawel dragon of Kraków legend. A heavy, deep-bodied crocodile-line
predator with its legs held straight under the body and long hind legs (it may have
walked on two legs at times), a short thick neck and a huge, tall, broad-snouted skull
with big serrated teeth; its droppings are packed with crushed bone, so it bit through
the skeletons of its prey like a tyrannosaur. Two rows of low scutes down the back.
Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted rust-brown
with dark cross-bands, a paler head and a cream belly (speculative). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/smok_wawelski.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Smok.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.08 * s * s


# Proportions from the LiterallyMiguel skeletal (Commons Smok_skeletal, after Niedzwiedzki
# et al. 2012): skull 0.12 of the length and very deep (depth 0.084 L), glenoid at 0.23 L,
# acetabulum at 0.43 L (0.18 L high), tail 0.55 L; back highest over the shoulders at
# 0.23 L, sloping to 0.21 L over the hips; trunk depth 0.135 L, belly 0.10 L above ground.
AXIS = [
    (-1.00, 0.360, 0.032, 0.062),
    (-0.95, 0.372, 0.048, 0.082),
    (-0.88, 0.378, 0.066, 0.094),
    (-0.82, 0.382, 0.076, 0.100),
    (-0.76, 0.388, 0.090, 0.102),
    (-0.68, 0.365, 0.092, 0.100),
    (-0.58, 0.342, 0.112, 0.124),
    (-0.46, 0.330, 0.134, 0.134),
    (-0.30, 0.325, 0.144, 0.128),
    (-0.16, 0.320, 0.130, 0.108),
    (-0.04, 0.330, 0.100, 0.085),
    (0.10, 0.336, 0.075, 0.065),
    (0.30, 0.330, 0.050, 0.045, sway(0.30)),
    (0.50, 0.307, 0.036, 0.034, sway(0.50)),
    (0.70, 0.260, 0.024, 0.026, sway(0.70)),
    (0.88, 0.190, 0.013, 0.014, sway(0.88)),
    (1.00, 0.140, 0.003, 0.003, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.10, -0.50, 0.29), (0.13, -0.47, 0.18), (0.125, -0.52, 0.07), (0.125, -0.54, 0.016)],
               radii=[0.062, 0.047, 0.036, 0.030], toes=5, toe_len=0.04, toe_r=0.011, toe_spread=60,
               stride=10, claw_len=0.018)
HIND = tt.Limb(pts=[(0.11, -0.14, 0.34), (0.145, -0.22, 0.21), (0.135, -0.10, 0.065), (0.135, -0.14, 0.016)],
               radii=[0.088, 0.064, 0.045, 0.035], toes=4, toe_len=0.07, toe_r=0.015, toe_spread=50,
               stride=-12, claw_len=0.022)

SPEC = tt.TetrapodSpec(
    name="Smok",
    axis=AXIS,
    blobs=[((0.10, -0.12, 0.32), (0.08, 0.14, 0.12), 25),          # thigh
           ((0.065, -0.73, 0.40), (0.05, 0.07, 0.07)),              # jaw muscles
           ((0.0, -0.82, 0.300), (0.066, 0.14, 0.052), 4),   # deep lower jaw / jowl
           ((0.058, -0.83, 0.468), (0.026, 0.055, 0.016), -6)],  # brow over the eye
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=12500,
    mouth=(-1.0, -0.74, 0.335, 0.350, 0.007),
    teeth=(10, 0.048, 0.010, -0.985, -0.77), lower_teeth=True,
    eyes=(-0.83, 0.440, 0.0145, (0.90, 0.62, 0.12)), eye_bulge=0.4,
    nostrils=(-0.975, 0.40),
    plates=[dict(xs=(0.026, -0.026), y0=-0.66, y1=0.95, step=0.055, size=0.024, taper=0.6, shrink=0.4,
                 follow=sway, col=(0.22, 0.12, 0.08), keel_col=(0.38, 0.24, 0.16), wide=1.1)],
    back=(0.32, 0.17, 0.10), flank=(0.58, 0.36, 0.22), belly=(0.86, 0.78, 0.62),
    pattern=("bands", (0.14, 0.08, 0.05), 18.0, 0.85, -0.55, 1.0),
    head=((0.66, 0.50, 0.36), -0.70, 0.35),
)

if __name__ == "__main__":
    tt.run(SPEC)
