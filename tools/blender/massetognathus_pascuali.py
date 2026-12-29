"""
Procedural Massetognathus pascuali (Middle-Late Triassic traversodontid cynodont, ~50 cm).

A cat-sized plant-eating relative of mammals from the Chañares beds of Argentina: a short,
deep head with broad cheeks (wide grinding cheek teeth), a stocky body, a medium tail and
semi-erect legs. Fur and whiskers are speculative; painted tawny with dark back stripes
and a pale belly. Built with nh_tri_tetrapod. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Massetognathus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.15) / 0.6)
    return 0.12 * s * s


def sag(y):
    """Relaxed dog-like tail: hangs from the hips in a soft curve, the end near the ground."""
    u = (y - 0.26) / 0.67
    return 0.025 + 0.255 * (1.0 - u) ** 1.3


# stocky traversodontid: short broad deep head (wide zygomatic arches), deep barrel chest,
# short semi-erect legs, long dog-like tail (~35% of length)
AXIS = [
    (-1.00, 0.262, 0.018, 0.018),
    (-0.965, 0.272, 0.045, 0.046),
    (-0.90, 0.290, 0.070, 0.068),
    (-0.82, 0.305, 0.100, 0.084),
    (-0.74, 0.312, 0.112, 0.090),
    (-0.66, 0.306, 0.106, 0.096),
    (-0.57, 0.305, 0.110, 0.112),
    (-0.42, 0.308, 0.148, 0.148),
    (-0.22, 0.310, 0.158, 0.152),
    (-0.02, 0.306, 0.142, 0.136),
    (0.13, 0.298, 0.110, 0.106),
    (0.26, 0.280, 0.070, 0.066),
    (0.44, sag(0.44), 0.044, 0.042, sway(0.44)),
    (0.64, sag(0.64), 0.028, 0.026, sway(0.64)),
    (0.82, sag(0.82), 0.014, 0.013, sway(0.82)),
    (0.93, sag(0.93), 0.004, 0.004, sway(0.93)),
]

FORE = tt.Limb(pts=[(0.11, -0.44, 0.23), (0.165, -0.42, 0.135), (0.16, -0.46, 0.040), (0.16, -0.48, 0.012)],
               radii=[0.050, 0.040, 0.030, 0.024], toes=5, toe_len=0.035, toe_r=0.010, toe_spread=65,
               toe_yaw=10, stride=12, claw_len=0.015)
HIND = tt.Limb(pts=[(0.10, 0.10, 0.25), (0.155, 0.04, 0.145), (0.155, 0.13, 0.045), (0.155, 0.10, 0.012)],
               radii=[0.062, 0.045, 0.031, 0.024], toes=5, toe_len=0.040, toe_r=0.011, toe_spread=60,
               toe_yaw=10, stride=-12, claw_len=0.016)


def whiskers(mb, surf, spec):
    for sx in (1, -1):
        for k in range(3):
            b = tt.Vector((sx * 0.045, -0.95, 0.272 + 0.008 * k))
            mb.add(nh.tube([b, b + tt.Vector((sx * 0.09, 0.01, 0.01 * (k - 1)))], [0.0025, 0.0005], sides=4),
                   (0.85, 0.82, 0.72))


SPEC = tt.TetrapodSpec(
    name="Massetognathus",
    axis=AXIS,
    blobs=[((0.075, -0.76, 0.290), (0.055, 0.08, 0.055)),            # deep cheeks
           ((0.09, 0.11, 0.24), (0.065, 0.10, 0.09), 25)],
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=9000,
    scale_bump=0.0010, scale_freq=90.0,
    mouth=(-0.995, -0.80, 0.256, 0.280, 0.004),
    teeth=(3, 0.009, 0.004, -0.99, -0.965),
    eyes=(-0.80, 0.355, 0.016, (0.30, 0.20, 0.10)),
    nostrils=(-0.995, 0.272),
    back=(0.40, 0.28, 0.16), flank=(0.66, 0.50, 0.32), belly=(0.90, 0.84, 0.70),
    pattern=("bands", (0.22, 0.15, 0.09), 30.0, 0.6, -0.6, 0.35),
    post=whiskers,
)

if __name__ == "__main__":
    tt.run(SPEC)
