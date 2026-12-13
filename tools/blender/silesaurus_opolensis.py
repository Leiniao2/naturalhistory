"""
Procedural Silesaurus opolensis (Late Triassic silesaurid, ~2.3 m) for map colonies.

A slender, long-legged four-footed relative of the first dinosaurs from Krasiejów in
southern Poland, about 230 million years ago (often placed at the base of the
bird-hipped dinosaurs). A small head on a long, thin neck, jaws with leaf-shaped teeth
and a toothless, probably horn-covered tip to the lower jaw, a light body, long thin
legs (the front ones shorter) and a long tail; built to cover ground fast. It cropped
plants and probably picked up beetles too. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py). Painted fawn with a darker back, pale belly and faint bars
(speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/silesaurus_opolensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Silesaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.22, 0.18, 0.14)


def sway(y):
    s = max(0.0, (y - 0.1) / 0.9)
    return 0.09 * s * s


# Head raised on an S-curved neck (Tamura size chart / TD restoration: head top 0.34-0.40 L);
# skull ~0.10 L with the beaked lower-jaw tip; shoulders lower than the hips.
AXIS = [
    (-1.00, 0.650, 0.005, 0.008),
    (-0.97, 0.660, 0.014, 0.020),
    (-0.92, 0.674, 0.022, 0.032),
    (-0.86, 0.688, 0.031, 0.044),
    (-0.80, 0.694, 0.034, 0.048),
    (-0.765, 0.678, 0.028, 0.036),
    (-0.72, 0.635, 0.032, 0.040),
    (-0.66, 0.570, 0.042, 0.052),
    (-0.58, 0.500, 0.060, 0.074),
    (-0.50, 0.460, 0.068, 0.084),
    (-0.40, 0.440, 0.072, 0.090),
    (-0.24, 0.445, 0.074, 0.090),
    (-0.08, 0.478, 0.068, 0.078),
    (0.05, 0.505, 0.053, 0.055),
    (0.22, 0.490, 0.033, 0.035, sway(0.22)),
    (0.45, 0.455, 0.020, 0.021, sway(0.45)),
    (0.72, 0.415, 0.010, 0.010, sway(0.72)),
    (1.00, 0.380, 0.002, 0.002, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.05, -0.50, 0.41), (0.066, -0.48, 0.26), (0.062, -0.52, 0.09), (0.062, -0.53, 0.012)],
               radii=[0.028, 0.020, 0.014, 0.012], toes=4, toe_len=0.022, toe_r=0.006, toe_spread=40,
               stride=12, claw_len=0.009)
HIND = tt.Limb(pts=[(0.05, 0.02, 0.49), (0.068, -0.07, 0.32), (0.066, 0.05, 0.12), (0.066, 0.00, 0.012)],
               radii=[0.054, 0.030, 0.018, 0.013], toes=4, toe_len=0.045, toe_r=0.008, toe_spread=40,
               stride=-14, claw_len=0.012)


def beak(co, n, c, spec):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.95, -0.985, co.y) * nh.smoothstep(0.672, 0.652, co.z))


SPEC = tt.TetrapodSpec(
    name="Silesaurus",
    axis=AXIS,
    blobs=[((0.05, 0.02, 0.45), (0.046, 0.10, 0.08), 25)],
    limbs=[FORE, HIND],
    voxel=0.0075, max_tris=8000,
    mouth=(-1.0, -0.80, 0.648, 0.668, 0.003),
    eyes=(-0.82, 0.708, 0.012, (0.80, 0.55, 0.15)),
    back=(0.42, 0.32, 0.22), flank=(0.66, 0.56, 0.42), belly=(0.90, 0.86, 0.76),
    pattern=("bands", (0.30, 0.22, 0.15), 26.0, 0.6, -0.5, 1.0),
    paint_extra=beak,
)

if __name__ == "__main__":
    tt.run(SPEC)
