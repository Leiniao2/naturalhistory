"""
Procedural Odontochelys semitestacea (Late Triassic stem turtle, ~40 cm) for map colonies
(Swim style).

The "toothed turtle with a half shell" from the coastal waters of Guizhou, China, about
220 million years ago. Its belly was already covered by a complete bony plastron, but
its back had no shell yet: only broad, flattened ribs and a row of small bony plates
along the spine. It still had teeth along the edges of its pointed snout, a fairly long
neck and a long tail, and paddled through shallow water. Built with the shared Triassic
tetrapod recipe (nh_tri_tetrapod.py): a wide, flat body with the broad ribs painted and
slightly raised on the back, a crisp pale plastron plate under the belly, small teeth and
paddle-like feet. Painted olive-green with darker rib grooves (speculative). Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/odontochelys_semitestacea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Odontochelys.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

PLASTRON = (0.86, 0.80, 0.58)
PLASTRON_SEAM = (0.55, 0.48, 0.32)
RIB = (0.12, 0.14, 0.07)


def sway(y):
    s = max(0.0, (y - 0.3) / 0.7)
    return 0.08 * s * s


# turtle body plan: an oval, gently domed disc of broad ribs over a flat plastron (disc ~43% of
# length, width ~0.5 of length), a long-snouted toothed head on a thick neck, tail ~30% of length,
# and clawed, webbed hands and feet rather than flippers (Li et al. 2008; IVPP casts)
AXIS = [
    (-1.00, 0.030, 0.014, 0.012),
    (-0.965, 0.036, 0.032, 0.028),
    (-0.92, 0.042, 0.046, 0.040),
    (-0.86, 0.046, 0.058, 0.050),
    (-0.81, 0.044, 0.056, 0.050),
    (-0.75, 0.034, 0.046, 0.044),
    (-0.67, 0.022, 0.050, 0.046),
    (-0.60, 0.012, 0.060, 0.050),
    (-0.53, 0.010, 0.150, 0.068),
    (-0.44, 0.012, 0.225, 0.092),
    (-0.30, 0.014, 0.262, 0.104),
    (-0.14, 0.012, 0.266, 0.102),
    (0.02, 0.008, 0.240, 0.092),
    (0.15, 0.000, 0.180, 0.066),
    (0.23, -0.004, 0.090, 0.050),
    (0.34, -0.008, 0.052, 0.040, sway(0.34)),
    (0.50, -0.012, 0.034, 0.028, sway(0.50)),
    (0.62, -0.014, 0.022, 0.020, sway(0.62)),
    (0.74, -0.014, 0.005, 0.005, sway(0.74)),
]

FORE = tt.Limb(pts=[(0.19, -0.42, -0.02), (0.30, -0.45, -0.045), (0.37, -0.50, -0.058)],
               radii=[0.044, 0.036, 0.028], toes=5, toe_len=0.068, toe_r=0.013, toe_spread=80,
               toe_yaw=35, toe_drop=0.004, claw_len=0.012)
HIND = tt.Limb(pts=[(0.16, 0.12, -0.02), (0.27, 0.18, -0.045), (0.33, 0.25, -0.058)],
               radii=[0.048, 0.038, 0.030], toes=5, toe_len=0.072, toe_r=0.014, toe_spread=80,
               toe_yaw=130, toe_drop=0.004, claw_len=0.012)


def ribs(co, n, c, spec):
    if -0.50 < co.y < 0.18 and n.z > 0.3:
        k = abs(math.sin((co.y + 0.52) * 38.0))
        c = nh.lerp(c, RIB, 0.85 * (1.0 - nh.smoothstep(0.0, 0.45, k)) * nh.smoothstep(0.02, 0.06, abs(co.x)))
    return c


def plastron_col(co, n):
    k = abs(math.sin((co.y + 0.5) * 22.0)) if abs(co.x) > 0.008 else 0.0
    seam = (1.0 - nh.smoothstep(0.0, 0.12, k)) + (1.0 - nh.smoothstep(0.003, 0.006, abs(co.x)))
    return nh.lerp(PLASTRON, PLASTRON_SEAM, min(1.0, seam) * 0.7)


def post(mb, surf, spec):
    # plastron: a flat plate just under the belly
    outline = []
    for i in range(24):
        a = i / 24 * math.tau
        x = 0.215 * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a))
        y = -0.16 + 0.36 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))
        outline.append((x, y, -0.078))
    plate = tt.panel(outline, 0.008)
    import bmesh
    bmesh.ops.subdivide_edges(plate, edges=plate.edges[:], cuts=3, use_grid_fill=True)
    mb.add(plate, plastron_col, smooth=False)
    # neural plates along the spine
    y = -0.50
    while y < 0.20:
        loc, nrm = surf.hit((0, y, 1.0), (0, 0, -1))
        if loc is not None:
            mb.add(nh.ellipsoid(loc, (0.012, 0.018, 0.006), subdivisions=2), (0.30, 0.32, 0.18))
        y += 0.045


SPEC = tt.TetrapodSpec(
    name="Odontochelys",
    axis=AXIS, power=2.0,
    limbs=[FORE, HIND],
    voxel=0.008, max_tris=8000,
    pivot="centre",
    mouth=(-1.0, -0.86, 0.026, 0.034, 0.004),
    teeth=(6, 0.007, 0.003, -0.985, -0.90),
    eyes=(-0.875, 0.068, 0.014, (0.80, 0.62, 0.15)),
    nostrils=(-0.99, 0.036),
    back=(0.34, 0.40, 0.22), flank=(0.50, 0.52, 0.32), belly=(0.78, 0.74, 0.56),
    pattern=("spots", (0.18, 0.22, 0.12), 18.0, 0.45),
    paint_extra=ribs,
    post=post,
)

if __name__ == "__main__":
    tt.run(SPEC)
