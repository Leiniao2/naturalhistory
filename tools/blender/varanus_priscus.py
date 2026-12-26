"""
Procedural Varanus priscus "Megalania" (Quaternary, Pleistocene Australia) for
map colonies. Built with nh_tri_tetrapod.py.

The largest lizard known to have lived: a giant monitor most recent estimates put
at around 5-5.5 m long. A classic heavy-bodied varanid: a long, low, wedge-shaped
head on a muscular neck, a deep barrel trunk, four powerful sprawling legs with
long claws, and a long, thick, laterally flattened tail. Dark, almost black body
with faint pale speckling, like a huge Komodo dragon. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/varanus_priscus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Megalania.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

TONGUE = (0.55, 0.15, 0.18)


def sway(y):
    s = max(0.0, (y - 0.15) / 0.85)
    return 0.07 * s * s


AXIS = [
    (-1.00, 0.040, 0.010, 0.012),
    (-0.92, 0.044, 0.030, 0.024),
    (-0.80, 0.048, 0.044, 0.032),
    (-0.68, 0.050, 0.038, 0.030),
    (-0.50, 0.052, 0.034, 0.032),
    (-0.22, 0.056, 0.062, 0.052),
    (0.05, 0.058, 0.072, 0.058),
    (0.28, 0.050, 0.050, 0.044, sway(0.28)),
    (0.55, 0.036, 0.028, 0.034, sway(0.55)),
    (0.80, 0.024, 0.014, 0.022, sway(0.80)),
    (1.00, 0.010, 0.004, 0.010, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.050, -0.46, 0.070), (0.115, -0.48, 0.048), (0.130, -0.52, 0.014), (0.130, -0.53, 0.005)],
               radii=[0.026, 0.020, 0.015, 0.010], toes=5, toe_len=0.040, toe_r=0.0075, toe_spread=78,
               toe_yaw=28, stride=12, claw_len=0.020)
HIND = tt.Limb(pts=[(0.060, 0.0, 0.075), (0.135, -0.01, 0.052), (0.155, 0.03, 0.015), (0.155, 0.02, 0.005)],
               radii=[0.030, 0.023, 0.017, 0.011], toes=5, toe_len=0.046, toe_r=0.0080, toe_spread=75,
               toe_yaw=32, stride=-12, claw_len=0.024)


def add_tongue(mb, surf, spec):
    hz = 0.044
    tip = Vector((0, -1.02, hz - 0.012))
    fork = tip + Vector((0, -0.05, -0.006))
    mb.add(nh.tube([tuple(tip + Vector((0, 0.03, 0))), tuple(fork)], [0.004, 0.003], sides=5), TONGUE)
    for sx in (-1, 1):
        mb.add(nh.tube([tuple(fork), tuple(fork + Vector((sx * 0.018, -0.03, 0)))], [0.003, 0.0], sides=5), TONGUE)
    return []


SPEC = tt.TetrapodSpec(
    name="Megalania",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0075, max_tris=15000,
    scale_bump=0.0018, scale_freq=42.0,
    eyes=(-0.72, 0.050, 0.014, (0.25, 0.20, 0.10)),
    nostrils=(-0.95, 0.040),
    teeth=(10, 0.010, 0.004, -0.95, -0.60),
    mouth=(-0.99, -0.55, 0.042, 0.052, 0.006),
    back=(0.07, 0.07, 0.08), flank=(0.13, 0.13, 0.13), belly=(0.34, 0.32, 0.26),
    pattern=("spots", (0.30, 0.28, 0.16), 30.0, 0.35),
    post=add_tongue,
)

if __name__ == "__main__":
    tt.run(SPEC, ground=(0.30, 0.27, 0.18))
