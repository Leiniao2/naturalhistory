"""
Procedural Trilophosaurus buettneri (Late Triassic archosauromorph, ~2.5 m).

A lizard-like plant eater from Texas: a short, deep skull with a toothless beak at the
front and broad, three-crested cheek teeth for slicing tough plants, a long body, a long
tail and sprawling, strong-clawed legs that may have helped it dig or climb. Built with
nh_tri_tetrapod; painted grey-olive with pale cross bands. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Trilophosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


BEAK = (0.24, 0.22, 0.18)


def sway(y):
    s = max(0.0, (y - 0.0) / 1.0)
    return 0.12 * s * s


# After the AMNH 7502 mount and the Wikipedia size chart (50 cm bar): short, deep, beaked skull
# (~0.08 L), short neck, deep trunk, tail ~0.55 L, semi-erect limbs lifting the hip to ~0.12 L.
AXIS = [
    (-1.00, 0.232, 0.008, 0.016),
    (-0.985, 0.240, 0.020, 0.036),
    (-0.955, 0.252, 0.036, 0.054),
    (-0.91, 0.264, 0.050, 0.064),
    (-0.86, 0.270, 0.060, 0.066),
    (-0.82, 0.266, 0.054, 0.058),
    (-0.77, 0.262, 0.056, 0.058),
    (-0.66, 0.262, 0.090, 0.084),
    (-0.48, 0.262, 0.112, 0.100),
    (-0.28, 0.262, 0.108, 0.096),
    (-0.12, 0.255, 0.080, 0.074),
    (0.04, 0.235, 0.054, 0.052, sway(0.04)),
    (0.30, 0.190, 0.033, 0.033, sway(0.30)),
    (0.62, 0.130, 0.016, 0.016, sway(0.62)),
    (1.00, 0.080, 0.003, 0.003, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.08, -0.62, 0.22), (0.16, -0.60, 0.15), (0.17, -0.63, 0.04), (0.17, -0.65, 0.010)],
               radii=[0.036, 0.028, 0.021, 0.018], toes=5, toe_len=0.042, toe_r=0.008, toe_spread=70,
               toe_yaw=20, stride=12, claw_len=0.024)
HIND = tt.Limb(pts=[(0.075, -0.12, 0.24), (0.165, -0.16, 0.17), (0.18, -0.09, 0.04), (0.18, -0.11, 0.010)],
               radii=[0.048, 0.033, 0.023, 0.019], toes=5, toe_len=0.052, toe_r=0.009, toe_spread=65,
               toe_yaw=25, stride=-12, claw_len=0.026)


def paint_extra(co, n, c, spec):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.95, -0.985, co.y))


SPEC = tt.TetrapodSpec(
    name="Trilophosaurus",
    axis=AXIS,
    blobs=[((0.05, -0.865, 0.258), (0.040, 0.045, 0.040))],
    limbs=[FORE, HIND],
    voxel=0.0075, max_tris=10000,
    mouth=(-0.99, -0.87, 0.222, 0.245, 0.004),
    eyes=(-0.875, 0.298, 0.010, (0.80, 0.55, 0.15)),
    nostrils=(-0.975, 0.255),
    back=(0.28, 0.29, 0.22), flank=(0.48, 0.48, 0.38), belly=(0.82, 0.80, 0.66),
    pattern=("bands", (0.74, 0.70, 0.54), 22.0, 0.7, -0.7, 1.0),
    paint_extra=paint_extra,
)

if __name__ == "__main__":
    tt.run(SPEC)
