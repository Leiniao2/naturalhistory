"""
Procedural Andrias matthewi (Matthew's giant salamander, early-middle Miocene, 18.5-12.5 Ma, of
Nebraska, Colorado and Saskatchewan) for map colonies (Swim style). Shape checked against
A. japonicus / A. davidianus photos and skeletons (tools/dossiers/animals/andrias_matthewi.md).

A cryptobranchid giant salamander about 2.3 m long, a close relative of the living
Chinese and Japanese giant salamanders: a very flat, broad, rounded head with a wide
mouth and tiny lidless eyes far forward on top, a long, flattened body with loose,
wrinkled skin folds running along both flanks (they breathe partly through the skin),
short, stubby, splayed legs with blunt toes and a tail compressed into a deep
paddle with a fin-like keel. Mottled olive-brown with darker blotches, paler below.
Built with the shared tetrapod recipe (nh_tri_tetrapod.py), like
mastodonsaurus_giganteus.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/andrias_matthewi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AndriasMatthewi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.08 * s * s


# (y, z, half-width, half-height[, x]) snout -> tail tip
AXIS = [
    (-1.00, 0.000, 0.060, 0.020),
    (-0.97, 0.000, 0.120, 0.030),
    (-0.90, 0.002, 0.160, 0.040),
    (-0.80, 0.004, 0.175, 0.048),
    (-0.70, 0.006, 0.165, 0.052),
    (-0.62, 0.006, 0.135, 0.055),   # neck
    (-0.50, 0.006, 0.145, 0.062),
    (-0.30, 0.006, 0.155, 0.066),
    (-0.05, 0.006, 0.155, 0.066),
    (0.15, 0.006, 0.140, 0.064),    # hips; the vent just behind, tail ~38% of the length
    (0.27, 0.008, 0.115, 0.070, sway(0.27)),
    (0.45, 0.010, 0.088, 0.084, sway(0.45)),
    (0.65, 0.012, 0.068, 0.085, sway(0.65)),
    (0.85, 0.012, 0.050, 0.074, sway(0.85)),
    (0.96, 0.012, 0.034, 0.052, sway(0.96)),
    (1.00, 0.012, 0.012, 0.022, sway(1.00)),   # blunt, rounded paddle tip (not a spike)
]

# low fin-like keel along the top of the tail
KEEL = [(y, z, hw, hh, sway(y)) for y, z, hw, hh in (
    (0.22, 0.070, 0.004, 0.004),
    (0.35, 0.082, 0.012, 0.018),
    (0.55, 0.094, 0.012, 0.024),
    (0.75, 0.090, 0.011, 0.022),
    (0.90, 0.070, 0.009, 0.016),
    (0.98, 0.040, 0.004, 0.006),
)]

# loose, wrinkled skin folds along the flanks, from behind the head to the hips
FOLDS = []
for i in range(11):
    y = -0.55 + i * 0.068
    FOLDS.append(((0.150, y, -0.012), (0.028, 0.045, 0.018)))

FORE = tt.Limb(pts=[(0.13, -0.52, -0.02), (0.21, -0.50, -0.04), (0.25, -0.55, -0.056), (0.26, -0.57, -0.060)],
               radii=[0.046, 0.038, 0.031, 0.027], toes=4, toe_len=0.052, toe_r=0.0125, sole=(0.034, 0.030, 0.010), toe_spread=95,
               toe_yaw=30, toe_drop=0.0, claws=False)
HIND = tt.Limb(pts=[(0.12, 0.13, -0.02), (0.21, 0.16, -0.04), (0.25, 0.21, -0.056), (0.26, 0.23, -0.060)],
               radii=[0.050, 0.040, 0.032, 0.028], toes=5, toe_len=0.054, toe_r=0.012, sole=(0.036, 0.032, 0.010), toe_spread=110,
               toe_yaw=60, toe_drop=0.0, claws=False)


def wrinkles(co, n, c, spec):
    # fine vertical creases on the skin folds and flanks, darker tubercles on the head
    if -0.6 < co.y < 0.22 and abs(n.x) > 0.4:
        k = abs(math.sin(co.y * 120.0 + 3.0 * math.sin(co.z * 40.0)))
        c = tt.nh.lerp(c, (0.16, 0.14, 0.08), 0.35 * (1.0 - tt.nh.smoothstep(0.0, 0.3, k)))
    return c


SPEC = tt.TetrapodSpec(
    name="AndriasMatthewi",
    axis=AXIS, power=2.3,
    lofts=[(KEEL, 2.0)],
    blobs=FOLDS,
    limbs=[FORE, HIND],
    voxel=0.0085, max_tris=10000,
    pivot="centre",
    scale_bump=0.003, scale_freq=30.0,
    mouth=(-1.0, -0.74, -0.004, -0.006, 0.006), mouth_min_x=0.2,
    eyes=(-0.88, 0.035, 0.008, (0.30, 0.25, 0.12), 0.085),
    back=(0.27, 0.22, 0.14), flank=(0.40, 0.33, 0.21), belly=(0.58, 0.51, 0.38),
    pattern=("spots", (0.13, 0.10, 0.06), 7.0, 0.75),
    paint_extra=wrinkles,
)

if __name__ == "__main__":
    tt.run(SPEC)
