"""
Procedural Kannemeyeria simocephalus (Middle Triassic dicynodont, ~3 m) for map colonies.

A big, barrel-bodied plant eater of the Karoo of South Africa: a long, narrow, high
snout ending in a horny beak, a pair of short tusks, a broad bony ridge over the
nostrils, a short tail and stout, semi-erect legs. Built with the shared Triassic
tetrapod recipe (nh_tri_tetrapod.py); painted dull olive-grey with a paler belly.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kannemeyeria_simocephalus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Kannemeyeria.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.22, 0.19, 0.15)

# Rows (y, z, half width, half height). Big skull ~0.18 L (skull ~0.5 m at ~3 m; Bogdanov and
# Tamura restorations, skull photos): long, narrow, high snout with a nasal ridge, beak and
# tusks turned down, high occiput with flaring squamosals; head carried low, below the
# back; barrel trunk, height ~0.36 L, belly ~0.3 H; short tail.
AXIS = [
    (-1.00, 0.215, 0.018, 0.036),
    (-0.97, 0.252, 0.030, 0.066),
    (-0.92, 0.296, 0.038, 0.088),
    (-0.86, 0.334, 0.043, 0.098),
    (-0.80, 0.366, 0.052, 0.105),
    (-0.75, 0.392, 0.080, 0.112),
    (-0.69, 0.418, 0.132, 0.120),
    (-0.63, 0.408, 0.118, 0.112),
    (-0.54, 0.405, 0.140, 0.150),
    (-0.44, 0.400, 0.190, 0.190),
    (-0.26, 0.395, 0.240, 0.215),
    (-0.04, 0.400, 0.250, 0.215),
    (0.18, 0.395, 0.205, 0.185),
    (0.34, 0.370, 0.125, 0.115),
    (0.46, 0.335, 0.062, 0.055),
    (0.55, 0.305, 0.026, 0.024),
    (0.60, 0.290, 0.004, 0.004),
]

FORE = tt.Limb(pts=[(0.17, -0.38, 0.30), (0.25, -0.36, 0.18), (0.24, -0.40, 0.06), (0.24, -0.42, 0.018)],
               radii=[0.088, 0.066, 0.052, 0.048], toes=5, toe_len=0.035, toe_r=0.016, toe_spread=70,
               stride=8, claw_len=0.016)
HIND = tt.Limb(pts=[(0.16, 0.20, 0.31), (0.20, 0.14, 0.18), (0.20, 0.22, 0.06), (0.20, 0.19, 0.018)],
               radii=[0.096, 0.072, 0.054, 0.048], toes=5, toe_len=0.035, toe_r=0.016, toe_spread=70,
               stride=-8, claw_len=0.016)


def tusks(mb, surf, spec):
    for sx in (1, -1):
        base = tt.Vector((sx * 0.058, -0.885, 0.255))
        tt.tusk(mb, base, (sx * 0.12, -0.25, -1.0), 0.085, 0.017, bend=(0, -0.3, 0), against=spec.flank)


def paint_extra(co, n, c, spec):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.93, -0.97, co.y) * nh.smoothstep(0.36, 0.30, co.z))


SPEC = tt.TetrapodSpec(
    name="Kannemeyeria",
    axis=AXIS,
    blobs=[((0.050, -0.885, 0.285), (0.038, 0.048, 0.058)),       # tusk (caniniform) bosses
           ((0.0, -0.865, 0.430), (0.028, 0.095, 0.026), -18),      # high nasal ridge
           ((0.0, -0.715, 0.528), (0.016, 0.085, 0.016)),           # intertemporal crest
           ((0.0, -0.83, 0.255), (0.055, 0.11, 0.040), 15)],       # lower jaw
    limbs=[FORE, HIND],
    voxel=0.011, max_tris=11000,
    mouth=(-1.0, -0.76, 0.215, 0.290, 0.005),
    eyes=(-0.765, 0.462, 0.017, (0.60, 0.42, 0.18)),
    nostrils=(-0.95, 0.33),
    back=(0.28, 0.27, 0.20), flank=(0.48, 0.46, 0.36), belly=(0.80, 0.76, 0.62),
    pattern=("mottle", (0.34, 0.33, 0.25), 6.0, 0.4),
    paint_extra=paint_extra,
    post=tusks,
)

if __name__ == "__main__":
    tt.run(SPEC)
