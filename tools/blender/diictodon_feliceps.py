"""
Procedural Diictodon feliceps (Late Permian dicynodont, ~45 cm) for map colonies.

A small, burrowing, plant-eating dicynodont, very common in the Late Permian Karoo
(~260-252 Ma) and also known from China and Zambia. A short, deep head (about a fifth of the
length) with a broad temporal region, eyes on the sides of a raised forehead and a snout that
drops steeply to a sharp-edged horny beak; many (probably male) individuals had a pair of
small tusks growing down beside the beak. A thick neck, a seal-like barrel trunk, a stub of a
tail, short semi-sprawling forelimbs with broad clawed digging hands, hind limbs more under
the body. Sandy buff-brown, paler beneath, with a dark beak (colour inferred).
Built with the shared tetrapod recipe (nh_tri_tetrapod.py); tusks added in `post`.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/diictodon_feliceps.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Diictodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.15, 0.12, 0.09)

# (y, z, half-width, half-height[, x]) beak tip -> tail stub. Head ~22% of length, trunk a
# deep barrel, tail a stub (Diictodon EF, Iziko burrow casts, Diictodon skeleton photos).
AXIS = [
    (-1.00, 0.200, 0.020, 0.026),
    (-0.975, 0.214, 0.044, 0.052),
    (-0.93, 0.244, 0.064, 0.078),
    (-0.87, 0.276, 0.082, 0.094),
    (-0.80, 0.290, 0.102, 0.100),
    (-0.73, 0.286, 0.104, 0.096),
    (-0.66, 0.272, 0.100, 0.096),
    (-0.56, 0.262, 0.140, 0.126),
    (-0.40, 0.258, 0.172, 0.146),
    (-0.20, 0.258, 0.178, 0.150),
    (0.00, 0.252, 0.166, 0.144),
    (0.14, 0.240, 0.132, 0.118),
    (0.24, 0.222, 0.086, 0.080),
    (0.31, 0.206, 0.040, 0.040),
    (0.35, 0.196, 0.004, 0.004),
]

FORE = tt.Limb(pts=[(0.13, -0.45, 0.20), (0.215, -0.43, 0.12), (0.215, -0.47, 0.036), (0.215, -0.49, 0.012)],
               radii=[0.052, 0.040, 0.031, 0.027], toes=5, toe_len=0.030, toe_r=0.011, toe_spread=75,
               toe_yaw=20, stride=8, claw_len=0.020)
HIND = tt.Limb(pts=[(0.12, 0.08, 0.20), (0.175, 0.03, 0.12), (0.175, 0.10, 0.036), (0.175, 0.08, 0.012)],
               radii=[0.062, 0.044, 0.032, 0.027], toes=5, toe_len=0.030, toe_r=0.011, toe_spread=70,
               toe_yaw=15, stride=-8, claw_len=0.014)


def beak(co, n, c, spec):
    k = nh.smoothstep(-0.925, -0.955, co.y) * nh.smoothstep(0.285, 0.255, co.z)
    return nh.lerp(c, BEAK, k)


def tusks(mb, surf, spec):
    for sx in (1, -1):
        tt.tusk(mb, (sx * 0.052, -0.905, 0.228), (sx * 0.08, -0.25, -1.0), 0.075, 0.012,
                bend=(0, 0.15, 0), against=spec.flank)


SPEC = tt.TetrapodSpec(
    name="Diictodon",
    axis=AXIS,
    blobs=[((0.12, 0.08, 0.20), (0.07, 0.10, 0.09), 20),
           ((0.074, -0.78, 0.270), (0.036, 0.070, 0.050))],     # broad temporal/cheek region
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=9000,
    scale_bump=0.0012, scale_freq=70.0,
    mouth=(-0.995, -0.84, 0.200, 0.232, 0.005),
    eyes=(-0.855, 0.318, 0.018, (0.30, 0.20, 0.10)),
    nostrils=(-0.965, 0.262),
    back=(0.46, 0.36, 0.24), flank=(0.62, 0.50, 0.35), belly=(0.85, 0.78, 0.63),
    pattern=("spots", (0.36, 0.27, 0.17), 12.0, 0.25),
    paint_extra=beak, post=tusks,
)

if __name__ == "__main__":
    tt.run(SPEC)
