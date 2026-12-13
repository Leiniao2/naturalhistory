"""
Procedural Plateosaurus trossingensis (formerly P. engelhardti; Late Triassic sauropodomorph, ~8 m) for map colonies.

A large, early long-necked plant-eater of the Norian of Germany, Switzerland and France,
standing on its hind legs as its skeleton shows it must have: a small, low skull with
leaf-shaped teeth, a long flexible neck, a heavy, deep body balanced over strong
columnar hind legs on four toes, a long, deep tail, and shorter arms whose hands carry a
big, curved thumb claw. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py). Painted olive brown with darker bands across the back and a pale
belly (speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/plateosaurus_trossingensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Plateosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.1) / 0.9)
    return 0.07 * s * s


# Proportions from Hartman's and Paul's skeletals (Mallison 2010 fig. 2G, 2A): head + neck
# ~0.22 of the length, trunk ~0.21, tail ~0.57; back top over the hips ~0.24 of the length,
# hip ~0.21; neck carried forward in a low S, head a little above the back.
AXIS = [
    (-1.00, 0.556, 0.006, 0.007),
    (-0.982, 0.560, 0.013, 0.015),
    (-0.955, 0.567, 0.019, 0.021),
    (-0.925, 0.574, 0.024, 0.026),
    (-0.898, 0.574, 0.025, 0.027),
    (-0.872, 0.562, 0.020, 0.024),
    (-0.83, 0.540, 0.023, 0.029),
    (-0.77, 0.505, 0.029, 0.036),
    (-0.70, 0.470, 0.037, 0.046),
    (-0.63, 0.445, 0.052, 0.064),
    (-0.56, 0.428, 0.080, 0.096),
    (-0.46, 0.420, 0.106, 0.122),
    (-0.34, 0.425, 0.120, 0.130),
    (-0.22, 0.436, 0.114, 0.118),
    (-0.12, 0.446, 0.094, 0.100),
    (0.02, 0.432, 0.072, 0.082),
    (0.20, 0.398, 0.052, 0.060, sway(0.20)),
    (0.40, 0.352, 0.036, 0.042, sway(0.40)),
    (0.60, 0.306, 0.023, 0.027, sway(0.60)),
    (0.80, 0.266, 0.012, 0.014, sway(0.80)),
    (1.00, 0.236, 0.003, 0.003, sway(1.00)),
]

LEGS = tt.Limb(pts=[(0.098, -0.13, 0.43), (0.118, -0.235, 0.27), (0.114, -0.145, 0.105), (0.114, -0.19, 0.022)],
               radii=[0.074, 0.048, 0.031, 0.024], toes=4, toe_len=0.06, toe_r=0.016, toe_spread=50,
               stride=10, claw_len=0.022, sole=(0.035, 0.045, 0.018))
ARMS = tt.Limb(pts=[(0.085, -0.50, 0.39), (0.108, -0.47, 0.29), (0.100, -0.545, 0.225), (0.096, -0.57, 0.205)],
               radii=[0.036, 0.027, 0.019, 0.016], toes=4, toe_len=0.036, toe_r=0.009, toe_spread=50,
               toe_drop=0.02, claw_len=0.016, stride=-8)


def thumb_claws(mb, surf, spec):
    for sx in (1, -1):
        pts = tt.limb_chain(ARMS, sx)
        hand = pts[-1]
        base = hand + Vector((sx * -0.012, -0.012, 0.004))
        mb.add(tt.curved_spike(base, (sx * -0.4, -1.0, -0.2), 0.038, 0.008, bend=(0, 0, -0.6)), tt.CLAW)


SPEC = tt.TetrapodSpec(
    name="Plateosaurus",
    axis=AXIS,
    blobs=[((0.088, -0.115, 0.40), (0.072, 0.13, 0.12), 25)],
    limbs=[LEGS, ARMS],
    voxel=0.0095, max_tris=12000,
    mouth=(-1.0, -0.925, 0.552, 0.560, 0.004),
    teeth=(7, 0.007, 0.003, -0.99, -0.935),
    eyes=(-0.912, 0.582, 0.009, (0.80, 0.60, 0.20)),
    back=(0.30, 0.30, 0.18), flank=(0.55, 0.52, 0.34), belly=(0.85, 0.80, 0.64),
    pattern=("bands", (0.16, 0.15, 0.09), 18.0, 0.9, -0.58, 0.7),
    post=thumb_claws,
)

if __name__ == "__main__":
    tt.run(SPEC)
