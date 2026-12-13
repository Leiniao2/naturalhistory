"""
Procedural Protosuchus richardsoni (Early Jurassic protosuchid crocodylomorph, Arizona) for map colonies.

An early land-living crocodile relative about 1 m long: a short, broad, triangular head with
sharp teeth and an enlarged fang in the lower jaw, a body carried on long, upright legs,
and two neat rows of square bony armour plates down the back and tail. It hunted small
animals on dry land rather than in water. Painted dusty brown with darker crossbands and a
pale belly (colour unknown). Built with nh_tri_tetrapod (erect, columnar legs; the old
nh_car_tetrapod version sprawled). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/protosuchus_richardsoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Protosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, y / 1.0)
    return 0.08 * s * s


# 2 units = 1 m (Colbert & Mook 1951). Skull 113 mm = 0.226 units, short and broad: a
# triangle widening to the quadrates (width ~0.6 of its length), low and flat-topped.
# Trunk carried high on columnar legs (hip ~0.17 m = 0.34 units); tail ~half the length.
AXIS = [
    (-1.000, 0.300, 0.016, 0.012),
    (-0.975, 0.302, 0.027, 0.018),
    (-0.930, 0.306, 0.038, 0.024),
    (-0.870, 0.312, 0.052, 0.032),
    (-0.815, 0.318, 0.066, 0.040),
    (-0.780, 0.322, 0.075, 0.044),
    (-0.745, 0.322, 0.052, 0.043),
    (-0.690, 0.322, 0.060, 0.052),
    (-0.600, 0.326, 0.094, 0.080),
    (-0.450, 0.332, 0.116, 0.094),
    (-0.300, 0.336, 0.118, 0.092),
    (-0.160, 0.336, 0.102, 0.082),
    (-0.050, 0.328, 0.074, 0.066),
    (0.150, 0.296, 0.052, 0.052, sway(0.15)),
    (0.400, 0.246, 0.034, 0.036, sway(0.40)),
    (0.650, 0.196, 0.020, 0.022, sway(0.65)),
    (0.850, 0.158, 0.010, 0.011, sway(0.85)),
    (1.000, 0.132, 0.003, 0.003, sway(1.00)),
]

# erect, parasagittal limbs under the body; hind legs longer and stouter than the front
FORE = tt.Limb(pts=[(0.070, -0.585, 0.300), (0.090, -0.560, 0.170), (0.090, -0.590, 0.050), (0.090, -0.600, 0.012)],
               radii=[0.040, 0.027, 0.018, 0.014], toes=5, toe_len=0.034, toe_r=0.007, toe_spread=50,
               stride=10, claw_len=0.012)
HIND = tt.Limb(pts=[(0.078, -0.170, 0.310), (0.104, -0.250, 0.190), (0.104, -0.140, 0.070), (0.104, -0.175, 0.012)],
               radii=[0.052, 0.034, 0.021, 0.015], toes=4, toe_len=0.050, toe_r=0.008, toe_spread=40,
               stride=-12, claw_len=0.013)

SPEC = tt.TetrapodSpec(
    name="Protosuchus",
    axis=AXIS,
    power=2.2,
    blobs=[((0.082, -0.19, 0.29), (0.050, 0.09, 0.08), 25),      # thigh muscle
           ((0.072, -0.58, 0.29), (0.032, 0.05, 0.05), 10)],      # shoulder
    limbs=[FORE, HIND],
    voxel=0.0065, max_tris=9000,
    scale_bump=0.0012,
    mouth=(-1.0, -0.79, 0.296, 0.300, 0.004),
    teeth=(9, 0.010, 0.003, -0.985, -0.81),
    lower_teeth=True,
    eyes=(-0.84, 0.348, 0.013, (0.85, 0.65, 0.15)),
    nostrils=(-0.99, 0.312, 0.008),
    plates=[
        # two rows of broad, square paramedian osteoderms down the back and tail
        dict(xs=(0.024, -0.024), y0=-0.70, y1=0.95, step=0.042, size=0.024, wide=1.15, taper=0.7, shrink=0.3,
             follow=sway, col=(0.30, 0.23, 0.15), keel_col=(0.44, 0.36, 0.25), height=0.9),
        # lateral tail ring scutes
        dict(xs=(0.058, -0.058), y0=-0.02, y1=0.55, step=0.042, size=0.017, wide=1.0, taper=0.7, shrink=0.3,
             follow=sway, col=(0.32, 0.25, 0.17), keel_col=(0.42, 0.34, 0.24), height=0.6),
    ],
    back=(0.36, 0.28, 0.18), flank=(0.54, 0.44, 0.30), belly=(0.84, 0.78, 0.62),
    pattern=("bands", (0.24, 0.18, 0.11), 9.0, 0.45, -0.7, 1.0),
)

if __name__ == "__main__":
    tt.run(SPEC)
