"""
Procedural Herrerasaurus ischigualastensis (Late Triassic herrerasaurid, ~4.5 m) for map
colonies.

One of the earliest large predatory dinosaurs, from the ~231-million-year-old Ischigualasto
Formation of Argentina, caught mid-stride: a long, deep, narrow skull with a slightly open
mouth of big recurved teeth, a fairly short neck, a deep chest, a long tail held straight
out, strong grasping arms about half the length of the legs, and long, powerful hind legs
on three main toes. Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py).
Painted rusty brown with dark blotches, an ochre flank and a cream belly (speculative).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/herrerasaurus_ischigualastensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Herrerasaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.05) / 0.95)
    return -0.09 * s * s


# Proportions from the skeletal on Commons (Herrerasaurus_skeletal, side) checked on the
# Senckenberg and Japanese mounts: skull 0.12 of the length (adult skulls up to 56 cm, Sereno &
# Novas 1992), neck 0.09, trunk 0.26, tail 0.53 held straight and slightly drooping; hip joint
# 0.22 L above the ground, top of the back 0.31 L; a deep, narrow chest (0.17 L deep);
# forelimbs under half the hindlimb length, femur ~ tibia, metatarsus ~ half the femur.
AXIS = [
    (-1.00, 0.575, 0.006, 0.010),
    (-0.97, 0.580, 0.018, 0.030),
    (-0.91, 0.590, 0.028, 0.046),
    (-0.85, 0.600, 0.036, 0.056),
    (-0.79, 0.608, 0.044, 0.062),
    (-0.75, 0.600, 0.040, 0.054),
    (-0.70, 0.572, 0.034, 0.044),
    (-0.64, 0.542, 0.040, 0.050),
    (-0.58, 0.505, 0.058, 0.076),
    (-0.50, 0.465, 0.084, 0.118),
    (-0.40, 0.440, 0.100, 0.150),
    (-0.26, 0.440, 0.100, 0.145),
    (-0.14, 0.460, 0.093, 0.118),
    (-0.04, 0.480, 0.080, 0.090),
    (0.06, 0.490, 0.062, 0.068),
    (0.24, 0.475, 0.044, 0.050, sway(0.24)),
    (0.46, 0.450, 0.030, 0.034, sway(0.46)),
    (0.70, 0.415, 0.017, 0.019, sway(0.70)),
    (1.00, 0.370, 0.003, 0.003, sway(1.00)),
]

LEGS = tt.Limb(pts=[(0.075, -0.10, 0.46), (0.095, -0.20, 0.28), (0.092, -0.06, 0.12), (0.092, -0.11, 0.018)],
               radii=[0.060, 0.038, 0.023, 0.017], toes=3, toe_len=0.07, toe_r=0.013, toe_spread=44,
               stride=-12, claw_len=0.024)
ARMS = tt.Limb(pts=[(0.062, -0.54, 0.44), (0.084, -0.50, 0.36), (0.076, -0.575, 0.325), (0.070, -0.60, 0.315)],
               radii=[0.028, 0.020, 0.015, 0.012], toes=3, toe_len=0.04, toe_r=0.008, toe_spread=30,
               toe_drop=0.025, claw_len=0.024, stride=8)

SPEC = tt.TetrapodSpec(
    name="Herrerasaurus",
    axis=AXIS,
    blobs=[((0.07, -0.12, 0.40), (0.060, 0.11, 0.10), 25),
           ((0.0, -0.88, 0.62), (0.028, 0.11, 0.020), 4)],
    limbs=[LEGS, ARMS],
    voxel=0.009, max_tris=12000,
    mouth=(-1.0, -0.78, 0.570, 0.582, 0.006),
    teeth=(11, 0.020, 0.0050, -0.99, -0.80), lower_teeth=True,
    eyes=(-0.805, 0.632, 0.013, (0.90, 0.55, 0.10)),
    nostrils=(-0.975, 0.598),
    back=(0.36, 0.20, 0.12), flank=(0.66, 0.45, 0.25), belly=(0.88, 0.80, 0.64),
    pattern=("spots", (0.20, 0.11, 0.07), 9.0, 0.7),
    head=((0.30, 0.16, 0.10), -0.74, 0.35),
)

if __name__ == "__main__":
    tt.run(SPEC)
