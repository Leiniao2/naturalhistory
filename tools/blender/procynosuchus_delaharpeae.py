"""
Procedural Procynosuchus delaharpeae (Late Permian cynodont, ~60 cm) for map colonies.

One of the earliest cynodonts, the group that led to mammals (Wuchiapingian, ~259-254 Ma,
Karoo of South Africa, Zambia, Germany, Russia). A low, long-bodied, semi-sprawling animal
with a fox-like skull that is broad across the cheek arches and tapers to a pointed snout,
long upper canines, a short thick neck, a long trunk without a lumbar waist and an unusually
long tail whose tall haemal arches suggest it was used to swim (Kemp 1980). Feet broad and
flat. Painted warm brown with a darker back, pale throat and belly and mottling (inferred).
Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py), like Thrinaxodon.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/procynosuchus_delaharpeae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Procynosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.30) / 0.75)
    return 0.12 * s * s


def sag(y):
    """Relaxed tail: sags in a soft curve from the hips, the end resting on the ground."""
    u = (y - 0.26) / 0.68
    return 0.02 + 0.22 * (1.0 - u) ** 1.5


# (y, z, half-width, half-height[, x]) snout -> tail tip. Skull ~18% of total length,
# trunk ~40%, tail ~38% (Procynosuchus_BW, Hamburg/Japan mounts, Kemp 1980 skeleton).
AXIS = [
    (-1.00, 0.246, 0.012, 0.012),
    (-0.96, 0.257, 0.038, 0.036),
    (-0.88, 0.276, 0.056, 0.056),
    (-0.80, 0.292, 0.072, 0.070),
    (-0.72, 0.300, 0.094, 0.080),
    (-0.65, 0.298, 0.104, 0.082),
    (-0.57, 0.288, 0.104, 0.088),
    (-0.47, 0.276, 0.134, 0.112),
    (-0.32, 0.282, 0.162, 0.130),
    (-0.14, 0.282, 0.166, 0.130),
    (0.02, 0.274, 0.150, 0.120),
    (0.14, 0.262, 0.118, 0.098),
    (0.26, 0.240, 0.078, 0.070),
    (0.40, sag(0.40), 0.052, 0.056, sway(0.40)),
    (0.56, sag(0.56), 0.036, 0.042, sway(0.56)),
    (0.72, sag(0.72), 0.024, 0.028, sway(0.72)),
    (0.86, sag(0.86), 0.012, 0.014, sway(0.86)),
    (0.94, sag(0.94), 0.004, 0.004, sway(0.94))]

FORE = tt.Limb(pts=[(0.12, -0.41, 0.22), (0.215, -0.40, 0.13), (0.215, -0.44, 0.042), (0.215, -0.46, 0.012)],
               radii=[0.052, 0.040, 0.030, 0.024], toes=5, toe_len=0.038, toe_r=0.009, toe_spread=70,
               toe_yaw=20, stride=12, claw_len=0.015)
HIND = tt.Limb(pts=[(0.11, 0.10, 0.23), (0.21, 0.05, 0.14), (0.21, 0.13, 0.046), (0.21, 0.10, 0.012)],
               radii=[0.064, 0.046, 0.032, 0.025], toes=5, toe_len=0.046, toe_r=0.010, toe_spread=70,
               toe_yaw=20, stride=-12, claw_len=0.015)

SPEC = tt.TetrapodSpec(
    name="Procynosuchus",
    axis=AXIS,
    blobs=[((0.11, 0.10, 0.22), (0.068, 0.105, 0.085), 25),
           ((0.080, -0.69, 0.284), (0.036, 0.065, 0.046))],   # zygomatic (cheek) arches
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=9500,
    scale_bump=0.0010, scale_freq=90.0,
    mouth=(-0.995, -0.70, 0.240, 0.260, 0.004),
    teeth=(4, 0.016, 0.0045, -0.975, -0.90),
    eyes=(-0.765, 0.328, 0.016, (0.33, 0.20, 0.09)),
    nostrils=(-0.985, 0.254),
    back=(0.30, 0.20, 0.12), flank=(0.52, 0.37, 0.23), belly=(0.86, 0.77, 0.62),
    pattern=("spots", (0.20, 0.13, 0.08), 14.0, 0.45),
    pattern2=("stripe", (0.24, 0.16, 0.09), 0.95, 0.10, 0.7),
)

if __name__ == "__main__":
    tt.run(SPEC)
