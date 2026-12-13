"""
Procedural Placerias hesternus (Late Triassic kannemeyeriiform dicynodont, ~3.5 m) for
map colonies.

One of the last and largest dicynodonts, a hippo-sized, barrel-bodied plant-eater known
from a bonebed of more than 40 individuals at the Placerias Quarry in Arizona, about
220 million years ago. A big head with a toothless, turtle-like horny beak and a pair of
short tusks growing down from bony bosses on the upper jaw, a short thick neck, a huge
round body on stout, semi-erect legs and a short tail. Built with the shared Triassic
tetrapod recipe (nh_tri_tetrapod.py). Painted grey-brown with a darker back and a pale
belly, the beak dark horn (speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/placerias_hesternus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Placerias.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.20, 0.17, 0.14)

# Rows (y, z, half width, half height). Big, deep dicynodont skull 0.20 L (Camp & Welles
# 1956 skull ~0.6 m; Petrified Forest / Rainbow Forest mounts) with a blunt, tall snout and
# hooked horny beak, skull roof nearly level with the shoulders; short thick neck; barrel
# trunk; short stub tail.
AXIS = [
    (-1.00, 0.330, 0.040, 0.060),
    (-0.985, 0.355, 0.060, 0.095),
    (-0.95, 0.380, 0.078, 0.122),
    (-0.89, 0.405, 0.094, 0.140),
    (-0.81, 0.430, 0.112, 0.150),
    (-0.73, 0.452, 0.132, 0.160),
    (-0.68, 0.468, 0.158, 0.160),    # high occiput, flaring squamosals
    (-0.61, 0.440, 0.140, 0.150),    # neck dips behind the skull
    (-0.56, 0.445, 0.160, 0.172),
    (-0.50, 0.448, 0.200, 0.200),
    (-0.30, 0.435, 0.250, 0.230),
    (-0.05, 0.445, 0.252, 0.232),
    (0.18, 0.435, 0.206, 0.190),
    (0.34, 0.410, 0.130, 0.120),
    (0.44, 0.372, 0.066, 0.058),
    (0.52, 0.336, 0.028, 0.025),
    (0.57, 0.316, 0.004, 0.004),
]

FORE = tt.Limb(pts=[(0.18, -0.40, 0.30), (0.25, -0.38, 0.18), (0.24, -0.42, 0.055), (0.24, -0.44, 0.016)],
               radii=[0.090, 0.070, 0.055, 0.050], toes=5, toe_len=0.035, toe_r=0.016, toe_spread=70,
               stride=8, claw_len=0.016)
HIND = tt.Limb(pts=[(0.17, 0.22, 0.33), (0.21, 0.15, 0.19), (0.21, 0.24, 0.055), (0.21, 0.21, 0.016)],
               radii=[0.100, 0.075, 0.058, 0.050], toes=5, toe_len=0.035, toe_r=0.016, toe_spread=70,
               stride=-8, claw_len=0.016)


def tusks(mb, surf, spec):
    for sx in (1, -1):
        # short, stout tusks growing down from the caniniform bosses
        base = tt.Vector((sx * 0.100, -0.885, 0.315))
        tt.tusk(mb, base, (sx * 0.25, -0.30, -1.0), 0.075, 0.022, bend=(0, -0.25, 0), against=spec.flank)


def paint_extra(co, n, c, spec):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.93, -0.965, co.y) * nh.smoothstep(0.50, 0.44, co.z))


SPEC = tt.TetrapodSpec(
    name="Placerias",
    axis=AXIS,
    blobs=[((0.095, -0.885, 0.345), (0.052, 0.055, 0.066)),    # caniniform (tusk) bosses
           ((0.0, -0.965, 0.288), (0.036, 0.042, 0.060), 25),   # hooked beak tip
           ((0.0, -0.87, 0.290), (0.074, 0.11, 0.048), 6),      # deep lower jaw
           ((0.09, -0.68, 0.44), (0.06, 0.09, 0.08))],          # jaw muscles behind the cheek
    limbs=[FORE, HIND],
    voxel=0.011, max_tris=11000,
    mouth=(-0.99, -0.76, 0.300, 0.350, 0.006),
    eyes=(-0.75, 0.545, 0.019, (0.55, 0.40, 0.20)),
    nostrils=(-0.975, 0.43),
    back=(0.30, 0.27, 0.24), flank=(0.50, 0.45, 0.38), belly=(0.78, 0.72, 0.60),
    pattern=("mottle", (0.36, 0.30, 0.25), 6.0, 0.4),
    paint_extra=paint_extra,
    post=tusks,
)

if __name__ == "__main__":
    tt.run(SPEC)
