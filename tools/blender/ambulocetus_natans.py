"""
Procedural Ambulocetus natans (Pakistan, early Eocene, ~49 Ma) for map colonies. Built with nh_pal_quad.py.

The "walking whale", a 3 m amphibious early whale that lived like a crocodile
in estuaries and coastal rivers. It had a long-snouted head, short limbs with huge
paddle-like hind feet for swimming, and a long powerful tail; it probably ambushed
prey from the water. Skin: dark grey-brown above, paler below (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ambulocetus_natans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AmbulocetusNatans.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import math  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
from mathutils import Matrix  # noqa: E402

SPEC = q.Spec(
    name="AmbulocetusNatans",
    # ~3 m long (Wikipedia; Thewissen et al. 1994/1996 skeleton): crocodile-like low body held just
    # off the ground on short legs, hips higher than the shoulders, forearm 17 cm, femur 29 cm and
    # hind feet longer than the femur (webbed, added in extra()), a long thick tail without flukes
    length=0.9, shoulder=0.60, hip=0.63, width=0.21, depth=0.21, belly=1.08,
    fore_r=0.06, hind_r=0.074, shin=0.8, foot="web", foot_r=0.055, hock=0.15, stride=0.08,
    neck_len=0.22, neck_angle=8, neck_r=0.11,
    head_len=0.36, head_w=0.25, head_h=0.31, snout=1.25, snout_r=(0.30, 0.12), snout_flat=0.7, snout_tilt=0,
    muzzle="carnivore",   # face rework 2: long narrow wedge snout tapering in width and depth (skull from the front)
    jaw=0.95, jaw_r=0.16, ear=0.06, ear_shape="round", eye=0.095, eye_pos=(0.19, -0.22, 0.28), eye_up=True,
    nose_col=(0.12, 0.1, 0.09),
    tail_len=0.82, tail_r=0.085, tail_angle=-16, tail_curl=-14,
    coat=(0.33, 0.30, 0.25), back=(0.22, 0.21, 0.18), pale=(0.58, 0.53, 0.44), pale_amt=0.8, skin=0.3, fur=0.5,
    voxel=0.012, max_tris=12000, ground=(0.36, 0.42, 0.28),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + teeth() below): archaeocete face (Ambulocetus
    # skull / Melbourne mount, Thewissen restorations; crocodile-like ambusher): a long toothed snout with
    # an interlocking tooth row, eyes high on the head under a brow, tiny ears, nostrils at the tip
    eye_style="set", eye_fwd=0.2, eye_sink=0.35, lid=0.15, iris=(0.12, 0.09, 0.05), brow=0.9,
    nose_pad=0.5, nostrils=0.3, nostril_style="slit", nostril_z=0.35, nostril_spread=0.9,
    lip=0.01, lip_corner=-0.25, lip_col=(0.23, 0.21, 0.17), face_res=1, ear_cup=0.4, ear_turn=10,
)



def extra(b, L):
    """The huge, probably webbed hind feet (longer than the femur): a broad flat paddle with five
    long splayed toes, turned out a little; the small front feet are the builder's."""
    s, c = L.s, L.s.coat
    P.neck_fill(b, L, 0.9)
    w = s.width * 0.78 * 1.05 * 1.02
    for sx, st in ((-1, s.stride), (1, -s.stride)):
        x, y = sx * w, L.hp.y + 0.03 + st
        out = 0.6 * sx                           # toes turned well out (semi-sprawling)
        x *= 1.15
        cx, cy = x + math.sin(out) * 0.11, y - math.cos(out) * 0.11
        b.add(q.nh.ellipsoid((cx, cy, 0.03), (0.085, 0.15, 0.03), rotation=Matrix.Rotation(-out, 3, "Z")), c)
        for i in range(5):
            a = out + (i / 4 - 0.5) * 0.7
            tx, ty = x + math.sin(a) * 0.23, y - math.cos(a) * 0.23
            b.add(q.nh.ellipsoid((tx, ty, 0.026), (0.026, 0.08, 0.026), rotation=Matrix.Rotation(-a, 3, "Z")), c)


def teeth(mb, L, surf, n=7, size=0.045, f0=0.25):
    """A row of conical teeth along each side of the mouth line (archaeocete snout): cones hanging
    from the upper lip edge, placed on the skin by casting inward from the side."""
    s, k = L.s, L.s.head_len
    lp = q.lip_points(L)
    for i in range(n):
        f = f0 + (0.97 - f0) * i / (n - 1)
        p = q.Vector(L.snout_pt(f)) + q.Vector((0, 0, -q._snout_r_at(s, f) * s.lip_z))
        for sx in (-1, 1):
            out = L.hv(sx, 0, -0.25)
            tgt = q.Vector(L.h(sx * q._snout_r_at(s, f) * s.snout_flat * 0.5, p.y, p.z))
            hit, n_ = surf.hit(tgt + out * 1.0, -out)
            ln = size * k * (1.25 if i in (n - 2,) else 1.0)
            base = hit - n_ * ln * 0.25 + L.hv(0, 0, 1) * ln * 0.1
            tip = base + L.hv(sx * 0.15, 0, -1) * ln
            mb.add(q.nh.tube([tuple(base), tuple(tip)], [ln * 0.32, 0.0], sides=6), (0.9, 0.86, 0.75))


def more(mb, L, surf):
    teeth(mb, L, surf, 10, 0.12, 0.15)   # big conical teeth (skull: crowns ~1/4 of the snout depth)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=more)
