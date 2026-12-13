"""
Procedural Lisowicia bojani (Late Triassic dicynodont, ~4.5 m, ~9 t) for map colonies.

The largest known non-mammal synapsid, an elephant-sized dicynodont from Lisowice in
southern Poland, about 210 million years ago. Unlike earlier sprawling dicynodonts it
stood on straight, pillar-like legs held under the body like a rhino or elephant. A
massive barrel-shaped body, a big deep head with a toothless horny beak flanked by two short, thick
caniniform processes (no tusks), a short neck and a stubby tail. Built
with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted grey-brown with
a darker back, faint mottling and a dark beak (speculative). Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/lisowicia_bojani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lisowicia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.12, 0.10, 0.08)

# Rows (y, z, half width, half height): beak tip -> deep dicynodont skull (0.22 L) -> short
# thick neck -> barrel trunk (highest over mid-back) -> short drooping tail. After the 2019
# erect-limbed restorations (Gornicki, Nobu Tamura) and the 2008 skeletal sketch.
AXIS = [
    (-1.00, 0.395, 0.040, 0.070),
    (-0.985, 0.420, 0.068, 0.112),
    (-0.95, 0.440, 0.084, 0.132),
    (-0.89, 0.455, 0.094, 0.140),
    (-0.81, 0.470, 0.106, 0.146),
    (-0.73, 0.490, 0.120, 0.152),
    (-0.65, 0.515, 0.142, 0.168),
    (-0.54, 0.550, 0.205, 0.215),
    (-0.42, 0.575, 0.262, 0.262),
    (-0.22, 0.590, 0.290, 0.292),
    (0.00, 0.590, 0.292, 0.290),
    (0.18, 0.575, 0.255, 0.255),
    (0.31, 0.550, 0.205, 0.205),
    (0.40, 0.515, 0.125, 0.120),
    (0.46, 0.485, 0.055, 0.052),
    (0.52, 0.455, 0.030, 0.027),
    (0.57, 0.435, 0.004, 0.004),
]

# Erect pillar legs: humerus down and back (elbow points backwards), forearm down-forward;
# thigh down-forward, shin straight down; broad short-toed feet.
FORE = tt.Limb(pts=[(0.19, -0.40, 0.44), (0.21, -0.35, 0.26), (0.21, -0.40, 0.085), (0.21, -0.41, 0.025)],
               radii=[0.115, 0.088, 0.072, 0.068], toes=5, toe_len=0.058, toe_r=0.022, toe_spread=95, toe_drop=0.012,
               stride=6, claw_len=0.024, sole=(0.085, 0.088, 0.028))
HIND = tt.Limb(pts=[(0.19, 0.20, 0.46), (0.21, 0.15, 0.27), (0.21, 0.21, 0.085), (0.21, 0.20, 0.025)],
               radii=[0.125, 0.095, 0.075, 0.072], toes=5, toe_len=0.058, toe_r=0.022, toe_spread=95, toe_drop=0.012,
               stride=-6, claw_len=0.024, sole=(0.09, 0.092, 0.028))


def caniniforms(mb, surf, spec):
    """Lisowicia had no tusks: short, thick triangular caniniform processes of the upper jaw
    just behind the beak, sheathed in horn (dark like the beak)."""
    for sx in (1, -1):
        base = tt.Vector((sx * 0.072, -0.905, 0.360))
        tt.tusk(mb, base, (sx * 0.15, -0.10, -1.0), 0.055, 0.026, bend=(0, -0.2, 0),
                root=(0.30, 0.26, 0.21), tip=(0.62, 0.56, 0.46))


def paint_extra(co, n, c, spec):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.91, -0.95, co.y) * nh.smoothstep(0.50, 0.44, co.z))


SPEC = tt.TetrapodSpec(
    name="Lisowicia",
    axis=AXIS,
    blobs=[((0.068, -0.90, 0.40), (0.034, 0.045, 0.050)),      # caniniform bosses
           ((0.0, -0.95, 0.345), (0.052, 0.055, 0.060), 25),     # hooked beak tip
           ((0.0, -0.86, 0.345), (0.066, 0.10, 0.045), 6),      # lower jaw
           ((0.085, -0.68, 0.43), (0.055, 0.09, 0.07)),         # jaw muscles behind the cheek
           ((0.16, -0.40, 0.45), (0.11, 0.13, 0.13)),           # shoulders
           ((0.16, 0.20, 0.47), (0.12, 0.14, 0.14))],           # hips
    limbs=[FORE, HIND],
    voxel=0.012, max_tris=11000,
    scale_bump=0.0022, scale_freq=30.0,
    mouth=(-0.985, -0.76, 0.355, 0.420, 0.006),
    eyes=(-0.78, 0.545, 0.020, (0.45, 0.32, 0.18)),
    nostrils=(-0.975, 0.49),
    back=(0.30, 0.27, 0.23), flank=(0.50, 0.46, 0.40), belly=(0.70, 0.64, 0.55),
    pattern=("mottle", (0.36, 0.33, 0.29), 5.0, 0.45),
    paint_extra=paint_extra,
    post=caniniforms,
)

if __name__ == "__main__":
    tt.run(SPEC)
