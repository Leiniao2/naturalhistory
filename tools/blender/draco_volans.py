"""
Procedural Draco volans (living flying lizard, South and Southeast Asian rainforest
canopy) for map colonies. Built with nh_tri_tetrapod.py.

A small, slender lizard up to 22 cm long with a gliding membrane (patagium) spread
on five to seven greatly elongated ribs from each flank, shown here half-open at
rest. Olive-brown body, the membrane bright orange with dark bands, a yellow
throat flap (gular flag). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/draco_volans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DracoVolans.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

WING = (0.80, 0.42, 0.07)
WING_BAND = (0.22, 0.12, 0.05)
GULAR = (0.86, 0.72, 0.18)
RIB = (0.30, 0.18, 0.08)


def sway(y):
    s = max(0.0, (y - 0.15) / 0.85)
    return 0.07 * s * s


AXIS = [
    (-1.00, 0.028, 0.008, 0.009),
    (-0.93, 0.031, 0.017, 0.015),
    (-0.84, 0.033, 0.022, 0.018),
    (-0.74, 0.035, 0.018, 0.016),
    (-0.58, 0.037, 0.014, 0.014),
    (-0.34, 0.040, 0.022, 0.020),
    (-0.08, 0.042, 0.026, 0.022),
    (0.10, 0.036, 0.018, 0.016, sway(0.10)),
    (0.40, 0.024, 0.009, 0.008, sway(0.40)),
    (0.72, 0.014, 0.004, 0.0035, sway(0.72)),
    (1.00, 0.005, 0.0012, 0.0012, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.016, -0.38, 0.040), (0.045, -0.40, 0.028), (0.052, -0.43, 0.009), (0.052, -0.44, 0.003)],
               radii=[0.009, 0.007, 0.005, 0.0035], toes=5, toe_len=0.016, toe_r=0.0024, toe_spread=65,
               toe_yaw=20, stride=12, claw_len=0.005)
HIND = tt.Limb(pts=[(0.022, 0.0, 0.042), (0.054, -0.01, 0.030), (0.064, 0.02, 0.009), (0.064, 0.01, 0.003)],
               radii=[0.010, 0.008, 0.006, 0.0038], toes=5, toe_len=0.020, toe_r=0.0026, toe_spread=62,
               toe_yaw=24, stride=-12, claw_len=0.006)


def wing_col(co, n):
    r = abs(co.y)
    band = 0.5 + 0.5 * math.sin(r * 34.0)
    c = nh.lerp(WING, WING_BAND, nh.smoothstep(0.55, 0.82, band))
    if n.z < -0.25:
        c = nh.lerp(c, (0.55, 0.50, 0.40), 0.4)
    return c


def add_wings_and_gular(mb, surf, spec):
    out = []
    y1, y2 = -0.30, 0.12   # the patagium spans from behind the forelimb to the hip
    for sx in (-1, 1):
        root_f = Vector((sx * 0.018, y1, 0.040))
        root_b = Vector((sx * 0.022, y2, 0.040))
        tip_f = Vector((sx * 0.30, y1 + 0.03, 0.050))
        tip_m = Vector((sx * 0.37, (y1 + y2) / 2, 0.056))
        tip_b = Vector((sx * 0.30, y2 - 0.03, 0.050))
        pts = [root_f, tip_f, tip_m, tip_b, root_b]
        mb.add(tt.panel(pts, 0.004), wing_col)
        # the long ribs holding the membrane out, just proud of its surface
        for k in range(5):
            t = k / 4.0
            base = Vector((sx * 0.02, y1 + (y2 - y1) * t, 0.041))
            tip = root_f.lerp(tip_f, 1.0) if k == 0 else None
            # interpolate a rib tip along the membrane's leading curve
            if t < 0.5:
                tip = tip_f.lerp(tip_m, t * 2.0)
            else:
                tip = tip_m.lerp(tip_b, (t - 0.5) * 2.0)
            out.append((nh.tube([base, tip], [0.0028, 0.0008], sides=4), RIB))
        # gular flag: a small flat flap under the throat
        gy = -0.62
        g0 = Vector((0, gy, 0.010))
        g1 = Vector((0, gy + 0.10, -0.030))
        g2 = Vector((0, gy + 0.02, -0.045))
        mb.add(tt.panel([g0, g1, g2], 0.003), GULAR)
    for bm, col in out:
        mb.add(bm, col)


SPEC = tt.TetrapodSpec(
    name="DracoVolans",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0026, max_tris=6500,
    scale_bump=0.0008, scale_freq=90.0,
    eyes=(-0.78, 0.034, 0.007, (0.55, 0.40, 0.10)),
    nostrils=(-0.96, 0.029),
    back=(0.24, 0.26, 0.14), flank=(0.40, 0.40, 0.24), belly=(0.76, 0.72, 0.54),
    pattern=("bands", (0.16, 0.16, 0.08), 26.0, 0.3),
    post=add_wings_and_gular,
)

if __name__ == "__main__":
    tt.run(SPEC)
