"""
Procedural Longisquama insignis (Middle-Late Triassic diapsid, ~15 cm body) for map
colonies.

A small, lizard-like reptile known from a single partial skeleton from the Madygen
Formation of Kyrgyzstan. It is famous for the row of long, hockey-stick-shaped
appendages growing from its back, each longer than the body, which are usually
reconstructed as a paired fan of plumes held up over the back for display. A short
head with large eyes, a slim body, slender clawed limbs for climbing and a long tail.
Built with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py) plus flat ribbon
plumes. Painted green-brown with a pale belly, the plumes orange with dark tips
(speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/longisquama_insignis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Longisquama.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402

PLUME = (0.82, 0.46, 0.14)
PLUME_TIP = (0.18, 0.10, 0.06)
PLUME_BASE = (0.55, 0.40, 0.18)


def sway(y):
    s = max(0.0, (y - 0.0) / 0.95)
    return 0.12 * s * s


AXIS = [
    # drepanosauromorph head (Mirasaura, Spiekman et al. 2025): long tapering snout, domed
    # skull roof, big forward-set eyes; slightly humped shoulders under the crest
    (-1.00, 0.172, 0.004, 0.004),
    (-0.94, 0.180, 0.020, 0.017),
    (-0.86, 0.191, 0.037, 0.033),
    (-0.78, 0.202, 0.056, 0.056),
    (-0.72, 0.200, 0.052, 0.049),
    (-0.66, 0.192, 0.044, 0.041),
    (-0.56, 0.198, 0.068, 0.064),
    (-0.42, 0.204, 0.090, 0.078),
    (-0.25, 0.194, 0.090, 0.070),
    (-0.10, 0.185, 0.074, 0.060),
    (0.10, 0.160, 0.040, 0.035, sway(0.10)),
    (0.35, 0.130, 0.024, 0.021, sway(0.35)),
    (0.65, 0.090, 0.012, 0.011, sway(0.65)),
    (0.95, 0.060, 0.002, 0.002, sway(0.95)),
]

FORE = tt.Limb(pts=[(0.06, -0.55, 0.165), (0.15, -0.56, 0.135), (0.17, -0.60, 0.03), (0.17, -0.62, 0.008)],
               radii=[0.024, 0.019, 0.014, 0.011], toes=5, toe_len=0.05, toe_r=0.0055, toe_spread=80,
               toe_yaw=15, stride=14, claw_len=0.012)
HIND = tt.Limb(pts=[(0.06, -0.12, 0.165), (0.17, -0.08, 0.14), (0.19, 0.0, 0.03), (0.19, -0.03, 0.008)],
               radii=[0.030, 0.022, 0.016, 0.012], toes=5, toe_len=0.07, toe_r=0.006, toe_spread=80,
               toe_yaw=25, stride=-14, claw_len=0.012)


def plumes(mb, surf, spec):
    """A single median row of long appendages (Unwin & Benton; confirmed by Mirasaura, 2025 -
    the old paired 'wings' layout is now thought wrong), fanned in the body's midplane over the
    shoulders: narrow shafts with a hockey-stick distal blade curving back."""
    n = 11
    for i in range(n):
        t = i / (n - 1)
        y = -0.54 + 0.36 * t
        loc, nrm = surf.hit((0.0, y, 2.0), (0, 0, -1))
        if loc is None:
            continue
        loc = loc + Vector((0.004 * (1 if i % 2 else -1), 0, -0.01))
        th = math.radians(-16 + 62 * t)             # front ones lean forward, rear ones back
        ln = 0.52 + 0.30 * math.sin(math.pi * (0.25 + 0.75 * t))
        d = Vector((0.0, math.sin(th), math.cos(th)))
        back = Vector((0.0, math.cos(th), -math.sin(th)))
        pts, hw = [], []
        for k in range(11):
            u = k / 10
            pts.append(loc + d * (ln * u) + back * (0.22 * ln * u ** 3))
            hw.append(0.006 + 0.032 * nh.smoothstep(0.40, 0.75, u)
                      * (1.0 - 0.75 * nh.smoothstep(0.90, 1.0, u)))

        def col(co, _n, base=loc, l=ln):
            u = (co - base).length / l
            c = nh.lerp(PLUME_BASE, PLUME, nh.smoothstep(0.1, 0.4, u))
            return nh.lerp(c, PLUME_TIP, nh.smoothstep(0.80, 0.95, u))
        mb.add(tt.ribbon(pts, hw, back, 0.007), col)


SPEC = tt.TetrapodSpec(
    name="Longisquama",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.008, max_tris=8000,
    scale_bump=0.0012, scale_freq=70.0,
    mouth=(-0.995, -0.80, 0.166, 0.186, 0.003),
    eyes=(-0.80, 0.215, 0.026, (0.80, 0.55, 0.15)),
    back=(0.25, 0.30, 0.16), flank=(0.44, 0.48, 0.28), belly=(0.82, 0.80, 0.62),
    pattern=("bands", (0.14, 0.16, 0.09), 30.0, 0.6, 0.0, 1.0),
    post=plumes,
)

if __name__ == "__main__":
    tt.run(SPEC)
