"""
Procedural Hyperodapedon gordoni (Late Triassic rhynchosaur, ~1.3 m) for map colonies.

A stocky, barrel-bodied plant-eating archosauromorph from the Lossiemouth Sandstone of
Scotland (about 230 million years ago); its relatives are so common in Late Triassic
rocks of India, Brazil and Argentina that they make up most fossils in some beds. Its
skull is very broad at the back and narrows to a hooked, beak-like pair of tusk-like
premaxillae; the jaws held rows of teeth that sheared tough plants like secateurs. Short,
sprawling legs with clawed feet (the hind feet used for scratch-digging) and a short,
thick tail. Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted
grey-brown with pale yellowish spots and a cream belly (speculative). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/hyperodapedon_gordoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hyperodapedon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.30, 0.26, 0.20)


def sway(y):
    s = max(0.0, (y - 0.15) / 0.8)
    return 0.07 * s * s


# Proportions from Tamura's restorations (side, dorsal three-quarter), the Ann Arbor mount
# and the H. sanjuanensis life models (side, front): skull ~0.15 L, a broad triangle wider
# than long behind (flared cheeks, width ~1.1 x length) tapering to the narrow down-hooked
# premaxillary beak; short thick neck; deep barrel trunk; thick semi-erect limbs; heavy
# tail ~0.42 L.
AXIS = [
    (-1.00, 0.225, 0.014, 0.022),
    (-0.97, 0.245, 0.036, 0.048),
    (-0.92, 0.262, 0.070, 0.066),
    (-0.86, 0.276, 0.125, 0.085),
    (-0.80, 0.285, 0.175, 0.096),
    (-0.75, 0.290, 0.195, 0.100),
    (-0.71, 0.290, 0.170, 0.098),
    (-0.66, 0.288, 0.128, 0.096),
    (-0.58, 0.292, 0.135, 0.105),
    (-0.50, 0.295, 0.172, 0.135),
    (-0.32, 0.305, 0.215, 0.165),
    (-0.12, 0.305, 0.215, 0.160),
    (0.05, 0.295, 0.170, 0.125),
    (0.18, 0.275, 0.100, 0.080),
    (0.35, 0.245, 0.064, 0.054, sway(0.35)),
    (0.55, 0.205, 0.040, 0.034, sway(0.55)),
    (0.75, 0.165, 0.022, 0.018, sway(0.75)),
    (0.92, 0.135, 0.004, 0.004, sway(0.92)),
]

FORE = tt.Limb(pts=[(0.15, -0.45, 0.22), (0.285, -0.43, 0.17), (0.30, -0.47, 0.045), (0.30, -0.49, 0.016)],
               radii=[0.060, 0.050, 0.036, 0.030], toes=5, toe_len=0.04, toe_r=0.011, toe_spread=70,
               toe_yaw=20, stride=12, claw_len=0.02)
HIND = tt.Limb(pts=[(0.13, 0.03, 0.24), (0.28, 0.0, 0.18), (0.29, 0.06, 0.045), (0.29, 0.035, 0.016)],
               radii=[0.072, 0.056, 0.040, 0.032], toes=5, toe_len=0.05, toe_r=0.012, toe_spread=70,
               toe_yaw=25, stride=-12, claw_len=0.026)


def beak(mb, surf, spec):
    # the hooked premaxillary 'beak' curving down at the snout tip
    for sx in (1, -1):
        base = tt.Vector((sx * 0.012, -0.985, 0.235))
        mb.add(tt.curved_spike(base, (0, -0.4, -1.0), 0.055, 0.013, bend=(0, 0.5, 0)), BEAK)


def paint_extra(co, n, c, spec):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.95, -0.99, co.y))


SPEC = tt.TetrapodSpec(
    name="Hyperodapedon",
    axis=AXIS,
    blobs=[((0.12, -0.76, 0.26), (0.08, 0.07, 0.07))],
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=10000,
    mouth=(-0.97, -0.72, 0.222, 0.245, 0.005),
    eyes=(-0.81, 0.336, 0.020, (0.75, 0.55, 0.15)),
    back=(0.40, 0.27, 0.19), flank=(0.60, 0.43, 0.31), belly=(0.86, 0.77, 0.62),
    pattern=("spots", (0.26, 0.18, 0.13), 16.0, 0.45),
    paint_extra=paint_extra,
    post=beak,
)

if __name__ == "__main__":
    tt.run(SPEC)
