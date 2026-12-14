"""
Procedural Gerrothorax pulcherrimus (Late Triassic plagiosaurid temnospondyl, ~1 m) for
map colonies (Swim style).

A flattened bottom-dwelling amphibian from the lakes and rivers of Germany, Greenland and
Sweden, about 210 million years ago. Its very broad, short, almost semicircular head had
small eyes on top set close together, it kept three pairs of feathery external gills
behind the head all its life, and its flat body was armoured with a pavement of bony
plates. It lay in wait on the bottom and snapped at passing prey by raising its skull
rather than dropping its jaw. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py) plus crisp gill plumes. Painted mud-brown with darker mottling and
red gills (speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/gerrothorax_pulcherrimus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gerrothorax.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

GILL = (0.72, 0.22, 0.18)
GILL_TIP = (0.92, 0.50, 0.40)


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.10 * s * s


# (y, z, half width, half height[, x]) snout -> tail tip. Plagiosaurid plan: a very short, broad
# skull (length ~0.55 of its width, rounded snout, angular rear corners) as wide as the
# squat, flat trunk; no neck waist; short, deep, laterally flattened tail (~0.3 of length).
# Width/length ~0.36 (Bogdanov dorsal restoration; Schoch & Witzmann 2012 skeletons).
AXIS = [
    (-1.00, 0.000, 0.150, 0.012),
    (-0.975, 0.000, 0.235, 0.018),
    (-0.93, 0.001, 0.290, 0.024),
    (-0.86, 0.003, 0.322, 0.030),
    (-0.77, 0.004, 0.338, 0.035),
    (-0.69, 0.005, 0.342, 0.040),
    (-0.63, 0.006, 0.300, 0.046),
    (-0.48, 0.008, 0.318, 0.062),
    (-0.26, 0.009, 0.326, 0.068),
    (-0.06, 0.008, 0.300, 0.064),
    (0.10, 0.005, 0.225, 0.050),
    (0.22, 0.004, 0.120, 0.052, sway(0.24)),
    (0.38, 0.004, 0.080, 0.054, sway(0.44)),
    (0.54, 0.004, 0.048, 0.044, sway(0.66)),
    (0.70, 0.004, 0.010, 0.014, sway(0.86)),
]

# angular rear corners of the skull (quadratojugal horns) poking back and out past the gills
CORNERS = [((0.335, -0.665, 0.008), (0.052, 0.090, 0.026), 0.0, -28.0, 0.0)]

FORE = tt.Limb(pts=[(0.26, -0.50, -0.02), (0.38, -0.47, -0.035), (0.42, -0.52, -0.045), (0.43, -0.545, -0.045)],
               radii=[0.034, 0.027, 0.021, 0.018], toes=4, toe_len=0.040, toe_r=0.008, toe_spread=60,
               toe_yaw=35, toe_drop=0.0, claws=False)
HIND = tt.Limb(pts=[(0.20, 0.04, -0.02), (0.33, 0.07, -0.035), (0.37, 0.13, -0.045), (0.38, 0.155, -0.045)],
               radii=[0.038, 0.030, 0.023, 0.019], toes=5, toe_len=0.046, toe_r=0.008, toe_spread=60,
               toe_yaw=70, toe_drop=0.0, claws=False)


def gills(mb, surf, spec):
    for sx in (1, -1):
        for k in range(3):
            base = Vector((sx * (0.300 - k * 0.010), -0.615 + k * 0.028, 0.018))
            d = Vector((sx * 0.75, 0.55 + k * 0.30, 0.25)).normalized()
            pts = [base + d * 0.036 * i + Vector((0, 0.005 * i * i, 0)) for i in range(4)]
            mb.add(nh.tube(pts, [0.013, 0.011, 0.008, 0.0], sides=7),
                   lambda co, n, b=base: nh.lerp(GILL, GILL_TIP, nh.smoothstep(0.0, 0.09, (co - b).length)))
            # fringe filaments
            for i in range(1, 7):
                p = pts[0].lerp(pts[3], i / 7.0)
                for s2 in (-1, 1):
                    side = Vector((-d.y, d.x, 0)) * s2
                    ln = 0.024 * (1.0 - i / 9.0)
                    mb.add(tt.cone(p, p + side * ln + d * 0.010 + Vector((0, 0, 0.004)), 0.003, sides=4), GILL_TIP, smooth=False)


def head_lines(co, n, c, spec):
    if n.z > 0.3 and -0.685 < co.y < -0.64:
        c = nh.lerp(c, (0.14, 0.11, 0.08), 0.6 * (1.0 - nh.smoothstep(0.0, 0.02, abs(co.y + 0.662))))
    if co.y < -0.64 and n.z > 0.5:
        r = math.hypot(co.x * 1.0, (co.y + 0.66) * 1.2)
        k = abs(math.sin(r * 34.0))
        c = nh.lerp(c, (0.16, 0.13, 0.09), 0.35 * (1.0 - nh.smoothstep(0.0, 0.12, k)))
    return c


SPEC = tt.TetrapodSpec(
    name="Gerrothorax",
    axis=AXIS, power=2.25,
    blobs=CORNERS,
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=7000,
    pivot="centre",
    mouth=(-1.0, -0.66, -0.004, -0.004, 0.005), mouth_min_x=0.15,
    eyes=(-0.855, 0.030, 0.032, (0.80, 0.68, 0.25), 0.095),
    nostrils=(-0.965, 0.015, 0.07),
    plates=[dict(xs=(x, -x), y0=-0.58, y1=0.08 - x * 0.5, step=0.065, size=0.026, wide=1.2, taper=0.2,
                 col=(0.24, 0.20, 0.14), keel_col=(0.36, 0.30, 0.22), height=0.4)
            for x in (0.03, 0.09, 0.15, 0.21)],
    back=(0.30, 0.25, 0.17), flank=(0.44, 0.38, 0.26), belly=(0.78, 0.72, 0.56),
    pattern=("spots", (0.16, 0.13, 0.09), 10.0, 0.6),
    paint_extra=head_lines,
    post=gills,
)

if __name__ == "__main__":
    tt.run(SPEC)
