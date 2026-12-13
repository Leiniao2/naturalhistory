"""
Procedural Borealopelta markmitchelli (Early Cretaceous nodosaurid, Alberta).

A 5.5-metre nodosaur with no tail club: a broad, low body covered in a mosaic of rounded
and keeled osteoderm plates, a narrow pear-shaped head, a neck armoured with half-rings,
and a pair of long, curved shoulder spikes jutting forward and out. Coloured as the
preserved pigments suggest: reddish-brown on top fading to a pale belly (countershading).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/borealopelta_markmitchelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Borealopelta.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402
import nh_cre_armour as ar  # noqa: E402

# The builder's trunk is only three rows (hip, mid, chest) at one height, which made a flat-topped
# slab-sided box. This species script swaps in its own trunk rows (an arched back, highest over
# the hips, an egg-shaped cross-section and an oval outline from above) when the spec carries
# `_trunk`; nh_cre_armour reads the same rows, so the osteoderms follow the new surface. Other
# species are unaffected (the wrapper only acts on specs with `_trunk`).
_orig_rows = dn._axis_rows


def _rows(s):
    rows = _orig_rows(s)
    tr = getattr(s, "_trunk", None)
    if not tr:
        return rows
    return ([r for r in rows if r[0] > s.hip_y + 1e-6] + list(tr) +
            [r for r in rows if r[0] < s.chest_y - 1e-6])


dn._axis_rows = _rows

BACK = (0.42, 0.18, 0.10)
FLANK = (0.58, 0.34, 0.22)
BELLY = (0.84, 0.74, 0.58)
PLATE = (0.68, 0.46, 0.30)
SPIKE = (0.78, 0.64, 0.48)


def make():
    s = dn.DinoSpec(
        name="Borealopelta",
        paint=dn.make_paint(BACK, FLANK, BELLY, mottle=0.1),
        hip_y=0.28, hip_z=0.36, body_len=0.62, torso_w=0.28, torso_h=0.20, belly=0.0, chest_dz=-0.02,
        tail_len=0.86, tail_r=0.62, tail_droop=-0.08, tail_flat=1.3,
        neck_len=0.14, neck_rise=0.03, neck_r=0.075, neck_s=0.0,
        # skull broad behind and wedge-shaped from above, the snout blunt (Brown et al. 2017)
        head_rows=[(0.0, 0.0, 0.095, 0.065), (-0.05, -0.005, 0.092, 0.06), (-0.11, -0.018, 0.074, 0.048),
                   (-0.16, -0.028, 0.060, 0.042), (-0.185, -0.032, 0.048, 0.032), (-0.20, -0.034, 0.0, 0.0)],
        head_len=0.20, head_h=0.065, head_w=0.095,
        leg_r=0.08, leg_type="column", leg_x=0.04, toes=4, toe_len=0.04, toe_r=0.02, claw=0.01, stride=0.04,
        fore="leg", fore_type="bent", arm_r=0.06, fore_toes=5, shoulder_dy=0.06,
        eye_r=0.012, eye_pos=(-0.07, 0.025, 0.85), eye_col=(0.65, 0.45, 0.15), scales=0.002, voxel=0.01,
        max_tris=12000,
    )
    # (y, z, half width, half height), hip -> shoulder: back highest over the hips/mid-back, a
    # broad oval from above (max width ~0.37 of length incl. armour, Brown et al. 2017 mummy)
    s._trunk = [(0.28, 0.37, 0.22, 0.17), (0.18, 0.375, 0.27, 0.19), (0.04, 0.37, 0.30, 0.20),
                (-0.10, 0.355, 0.29, 0.195), (-0.22, 0.335, 0.26, 0.18), (-0.34, 0.31, 0.20, 0.155)]
    hb = s.head_base

    def crisp(mb, s):
        ys = [s.chest_y + 0.02 + 0.06 * k for k in range(12)]
        ar.scutes(mb, s, ys, [-70, -50, -30, -10, 10, 30, 50, 70], 0.034, PLATE, height=0.3)
        ys_t = [s.hip_y + 0.06 + 0.07 * k for k in range(7)]
        ar.spikes(mb, s, ys_t, 75, 0.04, 0.016, PLATE, back=0.6)
        # neck half-rings
        for k in range(2):
            y = s.chest_y - 0.05 - 0.05 * k
            ar.scutes(mb, s, [y], [-50, -20, 20, 50], 0.022, PLATE, height=0.4)
        # the great shoulder spikes, curving forward and out
        for sx in (1, -1):
            p, n = ar.surface(s, s.chest_y + 0.06, 70 * sx, inset=0.01)
            # parascapular spines: huge, curving out, back and up over the shoulders
            mid = p + Vector((sx * 0.09, 0.01, 0.04))
            tip = p + Vector((sx * 0.15, 0.09, 0.08))
            mb.add(cc.curved_cone(p, mid, tip, 0.035, sides=8), SPIKE)
            p, n = ar.surface(s, s.chest_y + 0.14, 78 * sx, inset=0.01)
            mb.add(cc.cone(p, p + Vector((sx * 0.10, -0.04, 0.0)), 0.025, sides=7), SPIKE)
        mb.add(nh.ellipsoid((0, hb.y - 0.18, hb.z - 0.045), (0.035, 0.022, 0.018), subdivisions=2), (0.2, 0.15, 0.12))
    s.crisp = crisp
    return s


if __name__ == "__main__":
    dn.run(make, "Borealopelta")
