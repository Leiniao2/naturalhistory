"""
Procedural Euoplocephalus tutus (Late Cretaceous ankylosaurid, Alberta).

A 5.5-metre armoured tank: a low, very broad body on short, splayed legs, a short, wide,
triangular skull with horn-like corners at the back, transverse bands of keeled osteoderms
across the neck, back and tail, a row of pointed spikes along each flank and a big two-lobed
bony club at the end of a stiff tail. Dark olive-brown hide, ochre armour, a pale belly; the
spikes and skull horns pale horn with dark tips, the club horn-sheathed.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/euoplocephalus_tutus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Euoplocephalus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402
import nh_cre_armour as ar  # noqa: E402

# The builder's trunk is only three rows (hip, mid, chest) at one height: a flat-topped, slab-sided
# box. This species script swaps in its own trunk rows (low arched back, egg-shaped section, a
# broad oval from above, widest over the hips) when the spec carries `_trunk`; nh_cre_armour reads
# the same rows, so the plates follow. Specs without `_trunk` are unaffected.
_orig_rows = dn._axis_rows


def _rows(s):
    rows = _orig_rows(s)
    tr = getattr(s, "_trunk", None)
    if not tr:
        return rows
    return ([r for r in rows if r[0] > s.hip_y + 1e-6] + list(tr) +
            [r for r in rows if r[0] < s.chest_y - 1e-6])


dn._axis_rows = _rows

BACK = (0.30, 0.28, 0.18)
FLANK = (0.42, 0.38, 0.26)
BELLY = (0.74, 0.68, 0.52)
PLATE = (0.62, 0.50, 0.30)
CLUB = (0.55, 0.45, 0.30)
# keratin (HORN_ALPHA): flank spikes, skull horns and the club; pale horn roots, dark tips
SPIKE = nh.contrast((0.68, 0.60, 0.44), FLANK, 0.2)
SPIKE_TIP = (0.16, 0.13, 0.10)


def make():
    s = dn.DinoSpec(
        name="Euoplocephalus",
        paint=dn.make_paint(BACK, FLANK, BELLY, stripe=(0.20, 0.18, 0.12), freq=14.0, stripe_amt=0.5),
        hip_y=0.28, hip_z=0.33, body_len=0.62, torso_w=0.30, torso_h=0.21, belly=0.0, chest_dz=-0.02,
        tail_len=0.80, tail_r=0.58, tail_droop=-0.05, tail_flat=1.5,
        neck_len=0.10, neck_rise=0.0, neck_r=0.07, neck_s=0.035,
        # skull 411 mm long x 478 mm wide (AMNH 5403, Wikipedia): ~0.08 L long, ~0.09 L wide
        head_rows=[(0.0, 0.0, 0.078, 0.055), (-0.045, -0.005, 0.08, 0.053), (-0.09, -0.02, 0.066, 0.043),
                   (-0.125, -0.032, 0.048, 0.032), (-0.14, -0.037, 0.0, 0.0)],
        head_len=0.14, head_h=0.055, head_w=0.08,
        leg_r=0.08, leg_type="column", leg_x=0.04, toes=4, toe_len=0.04, toe_r=0.02, claw=0.01, stride=0.04,
        fore="leg", fore_type="bent", arm_r=0.06, fore_toes=5, shoulder_dy=0.06,
        eye_r=0.012, eye_pos=(-0.07, 0.025, 0.85), eye_col=(0.65, 0.45, 0.15), scales=0.002, voxel=0.01,
        max_tris=12000,
    )
    # broad, flat, low-slung torso (Wikipedia: ~1.2-1.4 m high for 5.3 m)
    s._trunk = [(0.28, 0.34, 0.27, 0.165), (0.16, 0.342, 0.31, 0.18), (0.02, 0.336, 0.31, 0.185),
                (-0.12, 0.322, 0.28, 0.175), (-0.24, 0.305, 0.24, 0.16), (-0.34, 0.285, 0.19, 0.145)]
    # tail club: two big lateral knobs and a terminal one
    tip_c, _ = dn.tail_point(s, 0.9)
    s.blobs.append(((0.05, tip_c.y - 0.01, tip_c.z), (0.075, 0.07, 0.034), True))
    s.blobs.append(((0, tip_c.y + 0.05, tip_c.z), (0.045, 0.045, 0.03), False))
    hb = s.head_base

    def crisp(mb, s):
        # transverse bands of keeled plates over neck, back and the base of the tail
        ys = [s.chest_y - 0.02 + 0.075 * k for k in range(11)]
        ar.scutes(mb, s, ys, [-62, -38, -13, 13, 38, 62], 0.03, PLATE, height=0.5)
        ys_t = [s.hip_y + 0.08 + 0.08 * k for k in range(5)]
        ar.scutes(mb, s, ys_t, [-40, 0, 40], 0.022, PLATE, height=0.4)
        n0 = len(mb.bm.faces)

        def spike_col(co, n):
            _z, hw, _hh = ar.body_at(s, co.y)
            return nh.lerp(SPIKE, SPIKE_TIP, nh.smoothstep(0.25, 0.9, (abs(co.x) - hw * 0.95) / 0.075))
        ar.spikes(mb, s, [s.chest_y + 0.06 + 0.12 * k for k in range(5)], 80, 0.08, 0.022, spike_col, back=0.5, up=-0.2)
        mb.bm.faces.ensure_lookup_table()
        new = set(mb.bm.faces[n0:])
        dn.mark(mb, lambda f, c: f in new)
        # the club (fused into the tail) is horn too
        dn.mark(mb, lambda f, c: f.calc_center_median().y > club_y + 0.03)
        # horn-like corners at the back of the skull and the beak
        for sx in (1, -1):
            p = Vector((sx * 0.072, hb.y + 0.01, hb.z + 0.028))
            tip = p + Vector((sx * 0.04, 0.03, 0.01))
            dn.horn(mb, cc.cone(p, tip, 0.018, sides=6), p, tip, SPIKE, SPIKE_TIP)
        mb.add(nh.ellipsoid((0, hb.y - 0.132, hb.z - 0.034), (0.036, 0.02, 0.016), subdivisions=2), (0.2, 0.18, 0.15))
    s.crisp = crisp
    # club painted bone-coloured
    club_y = tip_c.y - 0.08
    s.paint = dn.make_paint(BACK, FLANK, BELLY, stripe=(0.20, 0.18, 0.12), freq=14.0, stripe_amt=0.5,
                            extra=lambda co, n, c: nh.lerp(c, CLUB, nh.smoothstep(club_y, club_y + 0.04, co.y)))
    return s


if __name__ == "__main__":
    dn.run(make, "Euoplocephalus")
