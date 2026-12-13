"""
Procedural Liliensternus liliensterni (Late Triassic coelophysoid theropod, ~5 m) for map
colonies.

One of the largest predatory dinosaurs of the Triassic, from the Trossingen beds of
Germany about 210 million years ago: a long, slender, fast two-legged hunter related to
Coelophysis but much bigger, with a long neck, a narrow skull with a pair of thin bony
crests along the top of the snout, long grasping three-fingered hands and a long
balancing tail. Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py).
Painted grey-brown with dark back bands, a cream belly and orange-red crests (speculative).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/liliensternus_liliensterni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Liliensternus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

CREST = (0.80, 0.32, 0.14)


def sway(y):
    s = max(0.0, (y - 0.15) / 0.85)
    return 0.09 * s * s


# Proportions from the Commons size chart (Liliensternus_Scale, 1 m grid) checked on
# Tamura's restoration and the Schleusingen mount: skull 0.095 of the length, neck 0.11,
# trunk 0.19, tail 0.60; back top over the hips 0.22 L, acetabulum ~0.19 L (femur 44 cm,
# tibia 41 cm on a 5.15 m animal); trunk depth 0.09 L, head carried at back height on a
# forward S-neck.
AXIS = [
    (-1.00, 0.425, 0.006, 0.008),
    (-0.97, 0.440, 0.014, 0.018),
    (-0.92, 0.452, 0.020, 0.026),
    (-0.86, 0.460, 0.026, 0.034),
    (-0.81, 0.462, 0.030, 0.036),
    (-0.78, 0.452, 0.022, 0.028),
    (-0.72, 0.430, 0.024, 0.028),
    (-0.64, 0.405, 0.032, 0.038),
    (-0.58, 0.380, 0.050, 0.058),
    (-0.48, 0.362, 0.066, 0.080),
    (-0.38, 0.352, 0.072, 0.088),
    (-0.28, 0.360, 0.070, 0.084),
    (-0.20, 0.366, 0.062, 0.078),
    (-0.10, 0.384, 0.044, 0.046),
    (0.10, 0.390, 0.030, 0.031, sway(0.10)),
    (0.30, 0.400, 0.021, 0.021, sway(0.30)),
    (0.50, 0.415, 0.014, 0.014, sway(0.50)),
    (0.70, 0.440, 0.009, 0.009, sway(0.70)),
    (0.88, 0.460, 0.005, 0.005, sway(0.88)),
    (1.00, 0.470, 0.002, 0.002, sway(1.00)),
]

LEGS = tt.Limb(pts=[(0.058, -0.20, 0.38), (0.078, -0.29, 0.245), (0.076, -0.17, 0.115), (0.076, -0.22, 0.016)],
               radii=[0.048, 0.030, 0.019, 0.014], toes=3, toe_len=0.062, toe_r=0.011, toe_spread=44,
               stride=13, claw_len=0.02)
ARMS = tt.Limb(pts=[(0.048, -0.56, 0.355), (0.064, -0.53, 0.29), (0.058, -0.60, 0.262), (0.054, -0.63, 0.248)],
               radii=[0.022, 0.016, 0.012, 0.010], toes=3, toe_len=0.032, toe_r=0.0058, toe_spread=30,
               toe_drop=0.02, claw_len=0.015, stride=-6)


def crests(mb, surf, spec):
    for sx in (1, -1):
        pts = []
        for i in range(9):
            t = i / 8
            y = -0.965 + 0.15 * t
            loc, n = surf.hit((sx * 0.008, y, 2.0), (0, 0, -1))
            if loc is None:
                continue
            pts.append(loc - Vector((0, 0, 0.004)))
        if len(pts) < 2:
            continue
        top = [p + Vector((sx * 0.004, 0, 0.004 + 0.022 * (1.0 - abs(2 * i / (len(pts) - 1) - 1.0) ** 1.6)))
               for i, p in enumerate(pts)]
        mb.add(tt.panel(pts + list(reversed(top)), 0.004), CREST, smooth=False)


SPEC = tt.TetrapodSpec(
    name="Liliensternus",
    axis=AXIS,
    blobs=[((0.056, -0.18, 0.33), (0.048, 0.10, 0.085), 25),
           ((0.0, -0.89, 0.428), (0.018, 0.05, 0.016))],
    limbs=[LEGS, ARMS],
    voxel=0.0085, max_tris=11000,
    mouth=(-1.0, -0.83, 0.426, 0.438, 0.004),
    teeth=(13, 0.014, 0.0038, -0.985, -0.845),
    eyes=(-0.835, 0.478, 0.011, (0.88, 0.58, 0.12)),
    back=(0.26, 0.24, 0.22), flank=(0.52, 0.48, 0.42), belly=(0.86, 0.82, 0.72),
    pattern=("bands", (0.14, 0.12, 0.10), 24.0, 0.75, -0.62, 1.1),
    head=((0.40, 0.34, 0.30), -0.78, 0.30),
    post=crests,
)

if __name__ == "__main__":
    tt.run(SPEC)
