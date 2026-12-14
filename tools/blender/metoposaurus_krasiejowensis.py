"""
Procedural Metoposaurus krasiejowensis (Late Triassic metoposaurid temnospondyl, ~2 m)
for map colonies (Swim style).

A large, flat-bodied amphibian known from hundreds of bones in the Carnian (about 228
million years ago) river and lake deposits of Krasiejów, Poland. Its broad, flat,
U-shaped skull had its eyes set unusually far forward and was lined with small sharp
teeth; the body was flattened like a giant salamander's, with short limbs and a short,
deep tail. It lurked on the bottoms of lakes and rivers, snapping up fish. Mass deaths
in drying pools are known for its relatives. Built with the shared Triassic tetrapod
recipe (nh_tri_tetrapod.py). Painted grey-brown with yellowish spots and a pale belly
(speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/metoposaurus_krasiejowensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Metoposaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.2) / 0.6)
    return 0.08 * s * s


# Proportions (model -1.0..0.8 = 1.8 units) from the Krasiejow mount, Gornicki's restoration
# and the Stuttgart M. diagnosticus skull roof (dorsal): skull 0.22 L, parabolic, 1.35 x as long
# as wide and widest at the back, very flat; orbits at 0.47 skull length from the snout tip,
# half-way between midline and margin (far forward for a temnospondyl); trunk about as wide
# as the skull, flat (width ~2.3 x depth); tail 0.35 L, laterally flattened with a low fin.
AXIS = [
    (-1.00, 0.000, 0.026, 0.010),
    (-0.98, 0.000, 0.052, 0.015),
    (-0.94, 0.000, 0.078, 0.019),
    (-0.88, 0.001, 0.100, 0.023),
    (-0.80, 0.002, 0.122, 0.027),
    (-0.72, 0.003, 0.142, 0.031),
    (-0.64, 0.004, 0.158, 0.035),
    (-0.605, 0.005, 0.166, 0.038),
    (-0.585, 0.006, 0.150, 0.042),
    (-0.565, 0.006, 0.112, 0.048),
    (-0.52, 0.006, 0.124, 0.055),
    (-0.40, 0.006, 0.138, 0.063),
    (-0.20, 0.006, 0.142, 0.066),
    (0.00, 0.006, 0.135, 0.063),
    (0.12, 0.006, 0.112, 0.058),
    (0.22, 0.008, 0.072, 0.064, sway(0.22)),
    (0.36, 0.010, 0.042, 0.072, sway(0.36)),
    (0.55, 0.010, 0.027, 0.064, sway(0.55)),
    (0.70, 0.008, 0.016, 0.040, sway(0.70)),
    (0.80, 0.006, 0.002, 0.004, sway(0.80)),
]

FORE = tt.Limb(pts=[(0.11, -0.48, -0.02), (0.22, -0.45, -0.04), (0.24, -0.50, -0.058), (0.25, -0.52, -0.062)],
               radii=[0.034, 0.027, 0.021, 0.018], toes=4, toe_len=0.04, toe_r=0.009, toe_spread=60,
               toe_yaw=35, toe_drop=0.0, claws=False)
HIND = tt.Limb(pts=[(0.10, 0.08, -0.02), (0.21, 0.12, -0.04), (0.23, 0.18, -0.058), (0.24, 0.20, -0.062)],
               radii=[0.040, 0.031, 0.024, 0.019], toes=5, toe_len=0.045, toe_r=0.009, toe_spread=60,
               toe_yaw=70, toe_drop=0.0, claws=False)


def head_lines(co, n, c, spec):
    # lateral-line sensory grooves on the skull roof
    if co.y < -0.60 and n.z > 0.6:
        import math
        r = math.hypot(co.x * 1.3, (co.y + 0.60) * 0.9)
        k = abs(math.sin(r * 42.0))
        c = tt.nh.lerp(c, (0.18, 0.17, 0.10), 0.30 * (1.0 - tt.nh.smoothstep(0.0, 0.12, k)))
    return c


SPEC = tt.TetrapodSpec(
    name="Metoposaurus",
    axis=AXIS, power=2.2,
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=10000,
    pivot="centre",
    mouth=(-1.0, -0.62, -0.006, -0.004, 0.005), mouth_min_x=0.15,
    teeth=(18, 0.012, 0.0038, -0.99, -0.64),
    eyes=(-0.81, 0.026, 0.014, (0.85, 0.70, 0.25), 0.058),
    back=(0.36, 0.35, 0.22), flank=(0.55, 0.50, 0.30), belly=(0.85, 0.75, 0.45),
    pattern=("spots", (0.17, 0.17, 0.10), 9.0, 0.55),
    paint_extra=head_lines,
)

if __name__ == "__main__":
    tt.run(SPEC)
