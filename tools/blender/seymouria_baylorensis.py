"""
Procedural Seymouria baylorensis (Early Permian seymouriamorph, ~60 cm) for map colonies.

A stocky, sturdy-limbed, reptile-like tetrapod well adapted to dry land (Cisuralian,
~290-272 Ma, Texas, Germany). A large, broad, flat, triangular skull (about a fifth of
the total length, as wide at the back as the chest) with eyes set high and well back,
a short neck, a barrel-shaped trunk on short, strong sprawling legs with broad five-toed
feet, and a medium, tapering tail (about a third of the length). Warm brown with darker
cross-bands and a cream throat and belly (colour inferred).
Built with the shared tetrapod recipe (nh_tri_tetrapod.py). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/seymouria_baylorensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Seymouria.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.30) / 0.55)
    return 0.05 * s * s


# (y, z, half-width, half-height[, x]) snout -> tail tip. Skull ~19% of length, flat and
# triangular from above; trunk barrel-shaped; tail ~33% (Seymouria_BW, Seymouria2, FMNH and
# Tambach mounts, Williston 1911 skeletal).
AXIS = [
    (-1.00, 0.158, 0.026, 0.016),
    (-0.97, 0.164, 0.060, 0.036),
    (-0.90, 0.174, 0.090, 0.054),
    (-0.80, 0.186, 0.118, 0.068),
    (-0.70, 0.196, 0.142, 0.080),
    (-0.63, 0.200, 0.150, 0.086),
    (-0.57, 0.198, 0.140, 0.090),
    (-0.50, 0.192, 0.150, 0.094),
    (-0.36, 0.196, 0.176, 0.112),
    (-0.18, 0.198, 0.184, 0.116),
    (0.00, 0.194, 0.174, 0.110),
    (0.14, 0.186, 0.140, 0.094),
    (0.26, 0.172, 0.094, 0.070),
    (0.40, 0.150, 0.060, 0.050, sway(0.40)),
    (0.56, 0.126, 0.038, 0.034, sway(0.56)),
    (0.72, 0.106, 0.019, 0.018, sway(0.72)),
    (0.83, 0.096, 0.004, 0.004, sway(0.83))]

FORE = tt.Limb(pts=[(0.14, -0.42, 0.16), (0.26, -0.43, 0.115), (0.27, -0.46, 0.034), (0.28, -0.48, 0.012)],
               radii=[0.052, 0.042, 0.032, 0.026], toes=5, toe_len=0.042, toe_r=0.011, toe_spread=80,
               toe_yaw=25, stride=10, claw_len=0.010)
HIND = tt.Limb(pts=[(0.13, 0.12, 0.16), (0.26, 0.09, 0.115), (0.27, 0.15, 0.036), (0.28, 0.13, 0.012)],
               radii=[0.062, 0.048, 0.034, 0.027], toes=5, toe_len=0.050, toe_r=0.012, toe_spread=80,
               toe_yaw=30, stride=-10, claw_len=0.010)

SPEC = tt.TetrapodSpec(
    name="Seymouria",
    axis=AXIS,
    blobs=[((0.12, 0.12, 0.16), (0.07, 0.10, 0.07), 25)],
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=9000,
    scale_bump=0.0012, scale_freq=80.0,
    mouth=(-0.995, -0.64, 0.150, 0.160, 0.005),
    teeth=(8, 0.008, 0.0035, -0.98, -0.80),
    eyes=(-0.73, 0.250, 0.019, (0.55, 0.42, 0.18)),
    nostrils=(-0.975, 0.176),
    back=(0.34, 0.24, 0.15), flank=(0.50, 0.37, 0.23), belly=(0.84, 0.76, 0.58),
    pattern=("bands", (0.18, 0.11, 0.06), 34.0, 0.7, -0.55, 0.85),
    pattern2=("spots", (0.26, 0.18, 0.10), 14.0, 0.3),
)

if __name__ == "__main__":
    tt.run(SPEC)
