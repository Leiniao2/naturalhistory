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
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

DARK = (0.24, 0.17, 0.11)
MANE = (0.13, 0.10, 0.07)


MUZZLE = (0.86, 0.80, 0.68)     # pale "mealy" muzzle of wild equids
NOSE = (0.30, 0.27, 0.25)       # dark grey lips and nostril rims

# ---------------------------------------------------------------- head (face rework)
# The head is lofted from cross-sections in the builder's head frame (t from the poll to the
# muzzle tip, in head lengths; off toward the forehead), measured on profile and front face photos
# of Przewalski's horse (living proxy) and the Hipparion skull: deep rounded jowls (depth ~0.48 L),
# a broad flat forehead with the orbits at its widest point (~0.42 L across), a narrow straight
# nasal bridge, then a deeper, soft muzzle with flared nostrils and a rounded chin.
# (t, half-width, half-depth, offset toward the forehead)
HEAD_PROFILE = [(0.00, 0.17, 0.18, 0.00), (0.12, 0.20, 0.22, -0.03), (0.25, 0.21, 0.27, -0.09),
                (0.36, 0.18, 0.24, -0.09), (0.48, 0.12, 0.16, -0.01), (0.62, 0.10, 0.13, 0.01),
                (0.76, 0.105, 0.135, 0.0), (0.86, 0.125, 0.145, -0.01), (0.95, 0.11, 0.12, 0.0),
                (1.00, 0.07, 0.07, 0.0)]
EYE_T, EYE_OFF = 0.27, 0.075
HEAD_L = 0.56   # poll to muzzle tip (~0.44 of withers height). The builder's own head (Spec.head_len
#                 BUILDER_HL) is kept short and thin so it stays hidden inside this loft: its cranium is an
#                 axis-aligned ellipsoid that stuck out of the forehead as a knob on a steeply carried head.
BUILDER_HL = 0.30


def head_section(t):
    for (t0, *a), (t1, *b) in zip(HEAD_PROFILE, HEAD_PROFILE[1:]):
        if t <= t1:
            f = nh.smoothstep(t0, t1, t)
            return tuple(x + (y - x) * f for x, y in zip(a, b))
    return tuple(HEAD_PROFILE[-1][1:])


def head_rot(L):
    """Local x: sideways, y: along the face (poll -> muzzle), z: toward the forehead."""
    return Matrix((Vector((1, 0, 0)), L.F, L.U)).transposed()


def head_pt(L, t, off, side=0.0):
    HL = HEAD_L
    return tuple(L.hb + L.F * (t * HL) + L.U * (off * HL) + Vector((side * HL, 0, 0)))


def head_local(L, co):
    HL = HEAD_L
    d = Vector(co) - L.hb
    return d.dot(L.F) / HL, d.dot(L.U) / HL, co[0] / HL


def horse_head(b, L, c):
    HL = HEAD_L
    rot = head_rot(L)
    for i in range(40):
        t = i / 39 * 0.985
        w, d, off = head_section(t)
        b.add(nh.ellipsoid(head_pt(L, t, off), (w * HL, 0.07 * HL, d * HL), subdivisions=3, rotation=rot), c)
    # broad flat forehead: the orbits are the widest point of the head, seen from the front
    b.add(nh.ellipsoid(head_pt(L, 0.22, 0.06), (0.195 * HL, 0.20 * HL, 0.11 * HL), subdivisions=3, rotation=rot), c)
    for sx in (-1, 1):
        # masseter: the big flat cheek muscle over the round jowl
        b.add(nh.ellipsoid(head_pt(L, 0.30, -0.13, sx * 0.12), (0.07 * HL, 0.15 * HL, 0.15 * HL), subdivisions=3,
                           rotation=rot), c)
        # flared nostril wings on the front of the muzzle
        b.add(nh.ellipsoid(head_pt(L, 0.90, 0.07, sx * 0.08), (0.045 * HL, 0.07 * HL, 0.06 * HL), subdivisions=3,
                           rotation=rot), c)
    # chin and soft upper lip
    b.add(nh.ellipsoid(head_pt(L, 0.85, -0.11), (0.07 * HL, 0.08 * HL, 0.05 * HL), subdivisions=3, rotation=rot), c)
    b.add(nh.ellipsoid(head_pt(L, 0.95, -0.03), (0.085 * HL, 0.05 * HL, 0.07 * HL), subdivisions=3, rotation=rot), c)


def head_paint(co, n, c, s):
    L = q.Layout(s)
    t, u, x = head_local(L, co)
    if t < -0.05 or t > 1.2:
        return c
    w, d, off = head_section(min(max(t, 0.0), 1.0))
    if abs(u - off) > d * 1.6 or abs(x) > w * 1.6:
        return c
    # pale mealy muzzle, dark grey lips and nostril area at the very front
    c = nh.lerp(c, MUZZLE, 0.85 * nh.smoothstep(0.70, 0.80, t))
    c = nh.lerp(c, NOSE, 0.85 * nh.smoothstep(0.84, 0.92, t))
    # mouth line: from the corner of the mouth (t 0.86) forward to the lips
    if t > 0.84 and abs(x) > 0.03:
        c = nh.lerp(c, (0.12, 0.10, 0.09), 0.85 * nh.smoothstep(0.016, 0.004, abs(u - (-0.085 + (t - 0.84) * 0.15))))
    # paler ring round the eye and darker brown forehead / nasal bridge (dun face)
    e = abs(t - EYE_T) + abs(u - EYE_OFF) * 0.8
    c = nh.lerp(c, MUZZLE, 0.18 * nh.smoothstep(0.08, 0.04, e) * nh.smoothstep(0.08, 0.14, abs(x)))
    if u - off > d * 0.55 and t > 0.3:
        c = nh.lerp(c, DARK, 0.25)
    return c


def cup_ear(base, height, width, depth, tilt_x, splay):
    """Closed, cupped, pointed horse ear open toward -Y, solidified, then posed (after equus_quagga.py)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.15], context="VERTS")
    for v in bm.verts:
        z01 = (v.co.z + 1) * 0.5
        taper = 0.15 + 0.85 * math.sin(math.pi * min(1.0, z01 * 0.92 + 0.08)) ** 0.8   # narrowing to a point
        v.co = Vector((v.co.x * width * taper, v.co.y * depth, z01 * height))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.007)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nh.transform(bm, Matrix.Rotation(math.radians(splay), 4, "Y") @ Matrix.Rotation(math.radians(tilt_x), 4, "X"))
    nh.transform(bm, Matrix.Translation(Vector(base)))
    return bm


def face_details(mb, L, surf):
    s = L.s
    for sx in (-1, 1):
        # ears: short, pointed, upright on the poll, turned a little forward and out
        base = Vector(head_pt(L, 0.05, 0.13, sx * 0.095))
        tipz = base.z

        def ear_color(co, n, tipz=tipz):
            inner = nh.smoothstep(-0.3, -0.8, n.y)
            tip = 0.8 * nh.smoothstep(tipz + 0.085, tipz + 0.12, co.z)
            col = nh.lerp(s.coat, MANE, tip)
            col = nh.lerp(col, MANE, 0.55 * nh.smoothstep(0.6, 1.0, abs(n.x)) * nh.smoothstep(tipz + 0.06, tipz + 0.12, co.z))
            return nh.lerp(col, MUZZLE, inner * 0.6 * (1.0 - tip))
        mb.add(cup_ear(tuple(base), 0.14, 0.042, 0.026, tilt_x=8, splay=sx * 16), ear_color)
        # nostrils: comma-shaped dark slits on the front of the muzzle
        p, nn = surf.near(head_pt(L, 0.95, 0.07, sx * 0.08))
        mb.add(nh.ellipsoid(tuple(p - nn * 0.007), (0.008, 0.010, 0.021), subdivisions=2, rotation=head_rot(L)),
               (0.03, 0.025, 0.02))
    side_toes(mb, L, surf)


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
                    head_paint)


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
    horse_head(b, L, c)
    # upright mane: a continuous flat crest from the poll to the withers
    pts = mane_line(L)
    rad = [0.035] + [0.058] * (len(pts) - 2) + [0.05]
    b.add(nh.tube([tuple(p) for p in pts], rad, sides=10, scale_xy=(0.42, 1.0)), MANE)
    # no forelock (wild equid): the upright mane runs on between the ears as a short brush
    b.add(nh.ellipsoid(head_pt(L, 0.03, 0.19), (0.016, 0.04, 0.03), rotation=head_rot(L)), MANE)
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
    # the builder's own head is shrunk inside the lofted horse head (horse_head); its eye ray lands
    # on the loft at EYE_T / EYE_OFF
    head_len=BUILDER_HL, head_r=(0.04, 0.05), snout_r=(0.03, 0.035), head_pitch=54, cranium=0.95, jaw=0.0,
    eye_t=EYE_T * HEAD_L / BUILDER_HL, eye_u=EYE_OFF * HEAD_L / 0.05, eye_r=0.025,
    ears="none", mane=0.0,
    tail_len=0.0,
    coat=(0.62, 0.48, 0.32), dark=(0.36, 0.27, 0.18), pale=(0.86, 0.80, 0.68),
    mane_col=MANE, shag=0.0, countershade=0.55, pattern=PATTERN,
    voxel=0.016, max_tris=4200, extra=extra, extra_details=face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
