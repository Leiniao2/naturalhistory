"""
Procedural Mastodonsaurus giganteus (Middle Triassic capitosaur temnospondyl, ~5 m) for
map colonies (Swim style).

One of the largest amphibians that ever lived, from the Ladinian (about 240 million
years ago) lake and delta deposits of southern Germany. Its huge, flat, broadly
triangular skull was over a metre long, a quarter of its length, with eyes close together on top and a
pair of big tusks in the lower jaw whose tips poked up through holes in the snout. A
flattened body, small, weak limbs and a deep, finned tail: it lived in the water like a
giant salamander or crocodile, ambushing fish and anything else that came near. Built
with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted olive-brown with
dark blotches, a pale belly and lateral-line grooves on the head (speculative). Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/mastodonsaurus_giganteus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mastodonsaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.3) / 0.7)
    return 0.12 * s * s


# Proportions from the Mastodonsaurus_Scale silhouette (after Schoch 1999: long swimming tail,
# ~28 trunk vertebrae) and the skulls in Stuttgart (front) and Moscow (dorsal): skull 0.24 of
# the length, a flat isosceles triangle 1.25 x as long as wide with straight sides and a
# narrow rounded snout, orbits in the back third close together on the roof; trunk 0.37,
# body ~0.1 L deep and ~1.7 x as wide; tail 0.35 L, laterally flattened with a low fin.
AXIS = [
    (-1.00, 0.000, 0.034, 0.010),
    (-0.97, 0.000, 0.060, 0.014),
    (-0.90, 0.000, 0.088, 0.020),
    (-0.80, 0.001, 0.118, 0.026),
    (-0.70, 0.003, 0.147, 0.033),
    (-0.60, 0.005, 0.178, 0.041),
    (-0.535, 0.006, 0.198, 0.046),
    (-0.505, 0.006, 0.150, 0.056),
    (-0.42, 0.006, 0.150, 0.076),
    (-0.20, 0.006, 0.172, 0.096),
    (0.00, 0.006, 0.168, 0.094),
    (0.18, 0.006, 0.145, 0.084),
    (0.32, 0.008, 0.090, 0.080, sway(0.32)),
    (0.48, 0.010, 0.050, 0.084, sway(0.48)),
    (0.70, 0.010, 0.028, 0.070, sway(0.70)),
    (0.90, 0.008, 0.012, 0.040, sway(0.90)),
    (1.00, 0.006, 0.002, 0.004, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.14, -0.40, -0.04), (0.23, -0.37, -0.06), (0.25, -0.42, -0.08), (0.26, -0.44, -0.085)],
               radii=[0.036, 0.029, 0.022, 0.019], toes=4, toe_len=0.04, toe_r=0.009, toe_spread=60,
               toe_yaw=35, toe_drop=0.0, claws=False)
HIND = tt.Limb(pts=[(0.12, 0.20, -0.04), (0.22, 0.24, -0.06), (0.24, 0.30, -0.08), (0.25, 0.32, -0.085)],
               radii=[0.042, 0.032, 0.025, 0.020], toes=5, toe_len=0.05, toe_r=0.010, toe_spread=60,
               toe_yaw=70, toe_drop=0.0, claws=False)


def tusks(mb, surf, spec):
    for sx in (1, -1):
        loc, n = surf.hit((sx * 0.032, -0.935, 1.0), (0, 0, -1))
        if loc is not None:
            # the big lower-jaw tusks poke up through holes in the snout: ivory, set off from the skin
            base, tip = loc - Vector((0, 0, 0.01)), loc + Vector((0, 0.006, 0.030))
            mb.add(tt.cone(base, tip, 0.009, sides=8), tt.nh.horn_gradient(base, tip, tt.IVORY, tt.IVORY_TIP),
                   smooth=False, alpha=tt.nh.IVORY_ALPHA)


def head_lines(co, n, c, spec):
    # lateral-line sensory grooves on the skull roof
    if co.y < -0.535 and n.z > 0.6:
        import math
        r = math.hypot(co.x * 1.2, (co.y + 0.535) * 0.9)
        k = abs(math.sin(r * 38.0))
        c = tt.nh.lerp(c, (0.18, 0.16, 0.10), 0.35 * (1.0 - tt.nh.smoothstep(0.0, 0.12, k)))
    return c


SPEC = tt.TetrapodSpec(
    name="Mastodonsaurus",
    axis=AXIS, power=2.4,
    limbs=[FORE, HIND],
    voxel=0.0095, max_tris=10000,
    pivot="centre",
    mouth=(-1.0, -0.54, -0.006, -0.004, 0.005), mouth_min_x=0.15,
    teeth=(18, 0.016, 0.0045, -0.99, -0.57),
    eyes=(-0.665, 0.040, 0.018, (0.80, 0.65, 0.20), 0.058),
    back=(0.24, 0.24, 0.15), flank=(0.40, 0.38, 0.24), belly=(0.80, 0.76, 0.60),
    pattern=("spots", (0.13, 0.13, 0.08), 8.0, 0.65),
    paint_extra=head_lines,
    post=tusks,
)

if __name__ == "__main__":
    tt.run(SPEC)
