"""
Procedural Drepanosaurus unguicaudatus (Late Triassic drepanosaur, ~50 cm) for map
colonies.

One of the strangest reptiles of the Triassic, from northern Italy and New Mexico about
210 million years ago: a chameleon-like climber with a small, pointed, bird-like head on
a long neck, a deep, humped back, and a hugely enlarged claw on the second finger of each
hand, probably used to rip open bark and rotten wood for insects. Its long, deep tail
curled and ended in a bony hook-like claw that helped it grip branches. Built with the
shared Triassic tetrapod recipe (nh_tri_tetrapod.py) plus crisp giant hand claws and the
tail hook. Painted leaf-green with yellow-ochre bands and a pale throat (speculative).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/drepanosaurus_unguicaudatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Drepanosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

CLAW = (0.30, 0.25, 0.18)
CLAW_TIP = (0.80, 0.74, 0.60)

# deep, laterally flattened tail: rises gently behind the hips, ends in a down-turned claw
# (skeletal diagram, Renesto et al.): tail ~45% of total length, trunk depth ~0.17 of length
TAIL = [(0.04, 0.180, 0.060, 0.080), (0.18, 0.200, 0.046, 0.070), (0.33, 0.225, 0.036, 0.060),
        (0.48, 0.250, 0.028, 0.050), (0.61, 0.268, 0.021, 0.040), (0.72, 0.272, 0.015, 0.028),
        (0.80, 0.258, 0.010, 0.017), (0.85, 0.232, 0.006, 0.009), (0.87, 0.212, 0.003, 0.004)]

AXIS = [
    (-1.00, 0.335, 0.003, 0.003),
    (-0.98, 0.338, 0.009, 0.010),
    (-0.95, 0.343, 0.018, 0.022),
    (-0.91, 0.350, 0.028, 0.036),
    (-0.87, 0.356, 0.034, 0.044),
    (-0.84, 0.355, 0.030, 0.038),
    (-0.80, 0.340, 0.024, 0.028),
    (-0.74, 0.315, 0.027, 0.032),
    (-0.68, 0.288, 0.036, 0.046),
    (-0.62, 0.262, 0.058, 0.085),
    (-0.53, 0.250, 0.075, 0.120),
    (-0.40, 0.245, 0.085, 0.135),
    (-0.26, 0.232, 0.085, 0.128),
    (-0.13, 0.212, 0.078, 0.108),
    (-0.04, 0.190, 0.068, 0.090),
] + TAIL

# short, flexed forelimbs (shortened humerus and radius) and larger hind limbs, sprawling
FORE = tt.Limb(pts=[(0.070, -0.52, 0.20), (0.115, -0.49, 0.11), (0.108, -0.55, 0.045), (0.108, -0.57, 0.012)],
               radii=[0.030, 0.025, 0.019, 0.016], toes=3, toe_len=0.024, toe_r=0.0075, toe_spread=40,
               stride=8, claw_len=0.010)
HIND = tt.Limb(pts=[(0.070, -0.03, 0.17), (0.135, -0.10, 0.105), (0.130, 0.00, 0.045), (0.130, -0.02, 0.012)],
               radii=[0.050, 0.036, 0.024, 0.019], toes=5, toe_len=0.042, toe_r=0.008, toe_spread=70,
               toe_yaw=10, stride=-10, claw_len=0.013)


def claws(mb, surf, spec):
    def col(co, n, b, ln):
        return nh.lerp(CLAW, CLAW_TIP, nh.smoothstep(0.3, 1.0, (co - b).length / ln))
    # giant claw of the second finger, sickle-shaped, sweeping forward and down
    for sx in (1, -1):
        foot = tt.limb_chain(FORE, sx)[-1]
        base = foot + Vector((0, -0.010, 0.022))
        pts = [base, base + Vector((0, -0.045, 0.034)), base + Vector((0, -0.094, 0.024)),
               base + Vector((0, -0.122, -0.020))]
        mb.add(nh.tube(pts, [0.017, 0.014, 0.008, 0.0], sides=8), lambda co, n, b=base: col(co, n, b, 0.15))
    # tail hook
    tip = Vector((TAIL[-1][0] * 0 + 0.0, TAIL[-1][0], TAIL[-1][1]))
    d = Vector((0, 0.5, -1.0)).normalized()
    mb.add(tt.curved_spike(tip, d, 0.085, 0.009, bend=Vector((0, -1.2, 0))),
           lambda co, n, b=tip: col(co, n, b, 0.08))


def throat(co, n, c, spec):
    if co.y < -0.55:
        c = nh.lerp(c, (0.86, 0.84, 0.62), 0.5 * nh.smoothstep(0.0, -0.6, n.z))
    return c


SPEC = tt.TetrapodSpec(
    name="Drepanosaurus",
    axis=AXIS,
    blobs=[((0.0, -0.38, 0.325), (0.050, 0.16, 0.070), -6),       # tall dorsal neural spines
           ((0.07, -0.03, 0.15), (0.045, 0.075, 0.060), 20)],
    limbs=[FORE, HIND],
    voxel=0.0085, max_tris=9000,
    mouth=(-1.0, -0.90, 0.330, 0.345, 0.004),
    eyes=(-0.895, 0.366, 0.015, (0.90, 0.75, 0.20)),
    back=(0.20, 0.36, 0.16), flank=(0.38, 0.56, 0.26), belly=(0.80, 0.82, 0.56),
    pattern=("bands", (0.78, 0.62, 0.20), 30.0, 0.6, -0.5, 0.80),
    paint_extra=throat,
    post=claws,
)

if __name__ == "__main__":
    tt.run(SPEC)
