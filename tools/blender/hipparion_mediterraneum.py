"""
Procedural Hipparion (Hipparion mediterraneum, Late Miocene of Greece and Turkey)
for map colonies: a slender, pony-sized three-toed horse.

Horse proportions (dossier tools/dossiers/animals/hipparion_mediterraneum.md): withers
about as high as the body is long, chest depth ~0.43 of withers height, a raised
withers and rounded croup, a deep wedge-shaped neck with an upright dark mane, a long
heavy horse head (skull ~0.45 of withers height) with the eye set far back, slim
cannons ending in a central hoof with the two small side toes held off the ground
behind the fetlock, and a full dark tail. Dun coat with a dark dorsal stripe, faint
leg barring, pale belly and muzzle (colour inferred from wild equids).
Built with nh_neo_quad.py (extra parts in this script). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hipparion_mediterraneum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HipparionMediterraneum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

DARK = (0.24, 0.17, 0.11)
MANE = (0.13, 0.10, 0.07)


def mane_line(L):
    """Spine of the upright mane: from the withers up the neck crest to the poll."""
    s = L.s
    gz = s.girth[1]
    n0, n1 = L.neck0, L.head0
    pts = [Vector((0, L.ys + 0.12, L.zf + gz * 1.08))]
    for i in range(7):
        t = i / 6
        p = n0.lerp(n1, 0.05 + t * 0.92)
        r = s.neck_r[0] * (1 - t) + s.neck_r[1] * t
        pts.append(p + Vector((0, 0, r * 0.95 + 0.045)))
    return pts


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def coat(co, n, c, s):
    L = q.Layout(s)
    # dark dorsal stripe along the spine, from the withers to the tail root
    if L.ys - 0.1 < co.y < L.yh + s.girth[0] and abs(co.x) < 0.035 and n.z > 0.5:
        c = nh.lerp(c, DARK, 0.65 * (1 - abs(co.x) / 0.035))
    # upright mane: everything within the crest around the mane line is dark hair
    m = Vector(co)
    if abs(m.x) < 0.06:
        pts = mane_line(L)
        d = min(_seg_dist(m, a, b) for a, b in zip(pts, pts[1:]))
        c = nh.lerp(c, MANE, 0.95 * nh.smoothstep(0.075, 0.05, d))
    return c


PATTERN = q.combine(coat, q.leg_bands(DARK, freq=16.0, amount=0.35, z0=0.12, z1=0.62),
                    q.lower_legs((0.22, 0.16, 0.11), z1=0.50, amount=0.85),
                    q.face((0.80, 0.74, 0.63), t0=0.80, amount=0.6))


def extra(b, L):
    s = L.s
    gy, gz = s.girth
    c = s.coat
    # withers: the raised ridge of the thoracic spines just behind the neck
    b.add(nh.ellipsoid((0, L.ys + 0.10, L.zf + gz * 0.78), (gy * 0.42, 0.26, gz * 0.36), subdivisions=3), c)
    # croup: rounded rump, a touch below the withers
    b.add(nh.ellipsoid((0, L.yh - 0.04, L.zh + gz * 0.42), (gy * 0.85, 0.24, gz * 0.5), subdivisions=3), c)
    # deep neck base into the chest (a horse neck is a wedge, not a pipe)
    b.add(nh.ellipsoid(tuple(L.neck0 + L.neck_dir * 0.08 + Vector((0, 0.0, -0.04))),
                       (gy * 0.78, 0.17, gz * 0.75), subdivisions=3), c)
    # jowl: the deep round cheek of the lower jaw
    HL = s.head_len
    b.add(nh.ellipsoid(L.h(0.28, 0, -s.head_r[1] / HL * 0.55), (s.head_r[0] * 0.95, HL * 0.17, s.head_r[1] * 0.75),
                       subdivisions=3), c)
    # upright mane: a continuous flat crest from the poll to the withers
    pts = mane_line(L)
    rad = [0.035] + [0.058] * (len(pts) - 2) + [0.035]
    b.add(nh.tube([tuple(p) for p in pts], rad, sides=10, scale_xy=(0.42, 1.0)), MANE)
    # forelock tuft between the ears
    b.add(nh.ellipsoid(L.h(0.12, 0, s.head_r[1] / HL * 0.95), (0.025, 0.04, 0.035)), MANE)
    # full tail: short dock, then long hair falling to the hocks, broad from the side
    root = Vector((0, L.yh + gy * 0.85, L.zh + gz * 0.45))
    tp = [root, root + Vector((0, 0.10, -0.06)), root + Vector((0, 0.17, -0.25)), root + Vector((0, 0.19, -0.50)),
          root + Vector((0, 0.17, -0.72))]
    b.add(nh.tube([tuple(p) for p in tp], [0.04, 0.05, 0.062, 0.055, 0.025], sides=12, scale_xy=(0.7, 1.0)), MANE)


def side_toes(mb, L, surf):
    """The two small lateral toes behind each fetlock, held off the ground."""
    s = L.s
    gy = s.girth[0]
    lt = s.leg_taper
    feet = [(-gy * 0.62, L.ys - s.stride, s.leg_r[0] * lt), (gy * 0.62, L.ys + s.stride * 0.8, s.leg_r[0] * lt),
            (-gy * 0.62, L.yh + s.stride * 0.7 * 0.7, s.leg_r[1] * lt * 0.9),
            (gy * 0.62, L.yh - s.stride * 0.7, s.leg_r[1] * lt * 0.9)]
    for x, y, r in feet:
        for sx in (-1, 1):
            p = Vector((x + sx * r * 0.62, y + r * 0.55, r * 0.75))
            mb.add(nh.tube([tuple(p + Vector((0, -r * 0.1, r * 0.55))), tuple(p)], [r * 0.32, r * 0.22], sides=6),
                   q.HOOF, alpha=nh.HORN_ALPHA)


SPEC = q.Spec(
    name="HipparionMediterraneum",
    leg_f=0.70, leg_h=0.71, length=0.90, girth=(0.21, 0.26), belly=1.12,
    leg_r=(0.066, 0.070), leg_taper=0.42, foot="hoof", foot_r=1.15, stride=0.15,
    neck_len=0.58, neck_angle=47, neck_r=(0.20, 0.12),
    head_len=0.56, head_r=(0.085, 0.12), snout_r=(0.052, 0.068), head_pitch=62, cranium=0.95,
    eye_t=0.30, eye_u=0.38, eye_r=0.024,
    ears="point", ear_size=0.10, mane=0.0,
    tail_len=0.0,
    coat=(0.62, 0.48, 0.32), dark=(0.36, 0.27, 0.18), pale=(0.86, 0.80, 0.68),
    mane_col=MANE, shag=0.0, countershade=0.55, pattern=PATTERN,
    voxel=0.016, max_tris=4200, extra=extra, extra_details=side_toes,
)

if __name__ == "__main__":
    q.main(SPEC)
