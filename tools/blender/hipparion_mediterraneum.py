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

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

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
HEAD_PROFILE = [(0.00, 0.17, 0.18, 0.00), (0.12, 0.22, 0.24, -0.04), (0.25, 0.235, 0.295, -0.11),
                (0.36, 0.20, 0.26, -0.10), (0.48, 0.12, 0.16, -0.01), (0.62, 0.10, 0.13, 0.01),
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
        b.add(nh.ellipsoid(head_pt(L, 0.29, -0.14, sx * 0.165), (0.075 * HL, 0.16 * HL, 0.16 * HL), subdivisions=3,
                           rotation=rot), c)
        # flared nostril wings on the front of the muzzle
        b.add(nh.ellipsoid(head_pt(L, 0.90, 0.07, sx * 0.09), (0.05 * HL, 0.07 * HL, 0.065 * HL), subdivisions=3,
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
    c = nh.lerp(c, NOSE, 0.8 * nh.smoothstep(0.88, 0.96, t))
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
        mb.add(nh.ellipsoid(tuple(p - nn * 0.007), (0.011, 0.012, 0.028), subdivisions=2, rotation=head_rot(L)),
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
    rad = [0.02, 0.05] + [0.066] * (len(pts) - 4) + [0.05, 0.024]
    b.add(nh.tube([tuple(p) for p in pts], rad, sides=10, scale_xy=(0.42, 1.0)), MANE)
    # no forelock (wild equid): the upright mane runs on between the ears as a short brush
    b.add(nh.ellipsoid(head_pt(L, 0.04, 0.15), (0.034, 0.05, 0.035), rotation=head_rot(L)), MANE)
    # full tail: short dock, then long hair falling to the hocks, broad from the side. REST: the
    # lowered croup (L.zh) leaves no room for the walking curve's absolute drop (-0.72 etc, tuned
    # for the standing croup height) without the tip clipping through the ground, so it trails
    # back along the ground instead, each point clamped to a small floor (after q.tail_rest()).
    root = Vector((0, L.yh + gy * 0.85, L.zh + gz * 0.45))
    if s.rest:
        floor = 0.03
        tp = [root]
        for seg in (Vector((0, 0.14, -0.05)), Vector((0, 0.16, -0.09)), Vector((0, 0.16, -0.04)),
                    Vector((0, 0.14, -0.01))):
            p = tp[-1] + seg
            p.z = max(p.z, floor)
            tp.append(p)
    else:
        tp = [root, root + Vector((0, 0.10, -0.06)), root + Vector((0, 0.17, -0.25)), root + Vector((0, 0.19, -0.50)),
              root + Vector((0, 0.17, -0.72))]
    b.add(nh.tube([tuple(p) for p in tp], [0.04, 0.05, 0.062, 0.055, 0.025], sides=12, scale_xy=(0.7, 1.0)), MANE)


# ---------------------------------------------------------------- horse legs (model-iterate 2026-12-28)
# The builder's legs are ellipsoid muscle blobs on a tube, which read as lumpy sticks. These are
# lofted from measured horse landmarks (heights as fractions of the chest floor zt = leg_f / leg_h,
# from side photos of Przewalski's horse and the Hipparion mounts): elbow at the chest floor, knee
# (carpus) 0.57 zt, hock 0.72 zt, fetlock 0.20 zt, coronet 0.07 zt; forearm and gaskin deep
# front-to-back and tapering to a flat knee / hock, thin cannon, a fetlock knob, a forward-sloping
# pastern and a hoof wider at the ground.

def limb(points, rx, ry, sides=14):
    """Loft through `points` with elliptical sections: rx sideways (model X), ry in the plane of
    the limb (front-back for an upright leg). Caps both ends."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        a, c = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        fwd = (c - a).normalized()
        side = Vector((1, 0, 0)) - fwd * fwd.x
        side.normalize()
        up = fwd.cross(side).normalized()
        rings.append([bm.verts.new(p + side * math.cos(k / sides * math.tau) * rx[i] +
                                   up * math.sin(k / sides * math.tau) * ry[i]) for k in range(sides)])
    for a, c in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


V = Vector
FEET = []   # (fetlock point, radius) per leg, for the side toes


def lower_leg(b, s, top, fet, foot_y, r, lc):
    """Cannon, fetlock, pastern and hoof below the knee / hock `top`."""
    x = fet.x
    cor = V((x, foot_y - r * 0.55, r * 0.95))
    toe = V((x, foot_y - r * 0.95, 0.0))
    b.add(limb([top, top.lerp(fet, 0.5), fet + V((0, 0, r * 0.35))], [r * 0.52, r * 0.42, r * 0.44],
               [r * 0.62, r * 0.50, r * 0.55], sides=12), lc)
    b.add(nh.ellipsoid(tuple(fet + V((0, r * 0.12, 0))), (r * 0.56, r * 0.68, r * 0.62), subdivisions=3), lc)
    b.add(limb([fet, cor], [r * 0.46, r * 0.50], [r * 0.52, r * 0.52], sides=12), lc)
    hoof = limb([cor + V((0, r * 0.05, r * 0.05)), (cor + toe) * 0.5, toe + V((0, r * 0.1, 0.0))],
                [r * 0.55, r * 0.64, r * 0.72], [r * 0.58, r * 0.70, r * 0.80], sides=14)
    b.add(hoof, q.colour_of(s, q.HOOFC))
    FEET.append((fet, r))


def horse_front(b, L, x, foot_y):
    s = L.s
    r = s.leg_r[0]
    zt, gz, ys = s.leg_f, s.girth[1], L.ys
    c, lc = q.colour_of(s, q.COAT), q.colour_of(s, q.LEG)
    dy = foot_y - ys
    sh = V((x * 0.80, ys - 0.07, zt + gz * 0.62))          # point of the shoulder
    el = V((x * 1.02, ys + 0.06, zt * 0.98))               # elbow, at the chest floor
    kn = V((x, ys + 0.02 + dy * 0.62, zt * 0.57))          # knee (carpus)
    fe = V((x, foot_y + r * 0.15, zt * 0.20))              # fetlock
    # upper arm: a heavy mass from the point of the shoulder back to the elbow, blending into the chest
    b.add(limb([sh + V((0, 0, gz * 0.25)), sh, (sh + el) * 0.5, el], [r * 1.0, r * 1.25, r * 1.3, r * 1.1],
               [r * 1.4, r * 1.6, r * 1.55, r * 1.2]), c)
    # forearm: deep and muscular at the top (in front), tapering to the flat knee
    b.add(limb([el + V((0, -r * 0.2, r * 0.3)), el.lerp(kn, 0.35), el.lerp(kn, 0.75), kn],
               [r * 1.02, r * 0.88, r * 0.66, r * 0.56], [r * 1.30, r * 1.05, r * 0.72, r * 0.58]), c)
    b.add(nh.ellipsoid(tuple(kn + V((0, -r * 0.05, 0))), (r * 0.60, r * 0.58, r * 0.85), subdivisions=3), lc)
    lower_leg(b, s, kn, fe, foot_y, r * 0.78, lc)


def horse_hind(b, L, x, foot_y):
    s = L.s
    r = s.leg_r[1]
    zt, gz, yh = s.leg_h, s.girth[1], L.yh
    c, lc = q.colour_of(s, q.COAT), q.colour_of(s, q.LEG)
    hip = V((x * 0.62, yh + 0.0, L.zh + gz * 0.15))
    hk = V((x, foot_y + r * 1.1, zt * 0.68))               # hock, behind the hoof
    st = V((x * 1.12, hk.y - zt * 0.30, zt * 1.04))        # stifle, at the flank fold, forward of the hock
    fe = V((x, foot_y + r * 0.45, zt * 0.20))
    # thigh and buttock: one big mass from the croup to the stifle and down the back to the gaskin
    b.add(limb([hip + V((0, 0.03, gz * 0.35)), hip, hip.lerp(st, 0.6), st], [r * 1.5, r * 1.85, r * 1.55, r * 1.05],
               [r * 2.1, r * 2.4, r * 2.0, r * 1.25]), c)
    # buttock: the hamstrings curve from behind the croup down into the back of the gaskin
    b.add(limb([V((x * 0.7, yh + r * 1.2, L.zh)), V((x * 0.9, yh + r * 1.4, zt * 1.0)), st.lerp(hk, 0.5) + V((0, r * 0.4, 0))],
               [r * 1.4, r * 1.15, r * 0.7], [r * 1.2, r * 1.05, r * 0.7]), c)
    # gaskin: deep front-to-back, thin from the side
    b.add(limb([st, st.lerp(hk, 0.45), hk + V((0, 0, r * 0.25))], [r * 0.95, r * 0.75, r * 0.52],
               [r * 1.35, r * 1.05, r * 0.62]), c)
    b.add(nh.ellipsoid(tuple(hk), (r * 0.52, r * 0.72, r * 0.80), subdivisions=3), lc)
    b.add(nh.ellipsoid(tuple(hk + V((0, r * 0.50, r * 0.40))), (r * 0.26, r * 0.30, r * 0.45), subdivisions=2), lc)  # point of hock
    lower_leg(b, s, hk, fe, foot_y, r * 0.72, lc)


def build(s):
    """nh_neo_quad.build with the horse legs above instead of the builder's legs.

    --rest: this script bypasses nh_neo_quad.build() (its own horse_front/horse_hind lofted legs
    instead of the builder's), so it needed its own rest_spec(s)/Layout(rs) branch (see
    diprotodon_optatum.py for the mechanism). The lofted horse-leg loft (limb()) has no folded-leg
    variant of its own, and squeezing it onto rest_spec's near-zero leg_f/leg_h collapsed the
    muscle-mass ellipsoids into an overlapping clump, so for REST only the legs fall back to the
    builder's own generic, already-folded leg_front_rest/leg_hind_rest (the lofted legs, side toes
    and hoof detail stay for the walking model only); the rest of the body (torso, neck, head,
    mane, tail) is all the species' own and reads off L, so it settles with the rest of the pose."""
    s._claws.clear()
    FEET.clear()
    rs = q.rest_spec(s) if s.rest else s
    L = q.Layout(rs)
    b = nh.MeshBuilder()
    q.torso(b, L)
    gy = rs.girth[0]
    if rs.rest:
        q.leg_front_rest(b, L, -gy * 0.62)
        q.leg_front_rest(b, L, gy * 0.62)
        q.leg_hind_rest(b, L, -gy * 0.62)
        q.leg_hind_rest(b, L, gy * 0.62)
    else:
        horse_front(b, L, -gy * 0.60, L.ys - s.stride)
        horse_front(b, L, gy * 0.60, L.ys + s.stride * 0.8)
        horse_hind(b, L, -gy * 0.62, L.yh + s.stride * 0.5)
        horse_hind(b, L, gy * 0.62, L.yh - s.stride * 0.7)
    q.neck_head(b, L)
    (q.tail_rest if rs.rest else q.tail)(b, L)   # no-op either way (tail_len=0.0; the tail is in extra())
    rs.extra(b, L)
    fused = b.fuse(voxel=rs.voxel * q.DETAIL, smooth=q.SMOOTH, smooth_factor=0.6, max_tris=int(rs.max_tris * q.TRIS))
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for lp in f.loops:
            cc = lp[col]
            nc = q.shade(rs, lp.vert.co, lp.vert.normal, (cc[0], cc[1], cc[2]))
            lp[col] = (nc[0], nc[1], nc[2], 1.0)
    surf = q.Surface(fused)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    mb = nh.MeshBuilder()
    mb.add(fused)
    q.details(mb, L, surf)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


def side_toes(mb, L, surf):
    """The two small lateral toes behind each fetlock, held off the ground."""
    for fet, r in FEET:
        for sx in (-1, 1):
            p = fet + V((sx * r * 0.42, r * 0.55, -r * 0.55))
            mb.add(nh.tube([tuple(p + V((0, -r * 0.15, r * 0.6))), tuple(p)], [r * 0.24, r * 0.16], sides=6),
                   q.HOOF, alpha=nh.HORN_ALPHA)


SPEC = q.Spec(
    name="HipparionMediterraneumRest" if REST else "HipparionMediterraneum",
    rest=REST,
    leg_f=0.66, leg_h=0.68, length=0.90, girth=(0.24, 0.29), belly=1.12,
    leg_r=(0.066, 0.070), leg_taper=0.42, foot="hoof", foot_r=1.15, stride=0.15,
    neck_len=0.58, neck_angle=47, neck_r=(0.23, 0.145),
    # the builder's own head is shrunk inside the lofted horse head (horse_head); its eye ray lands
    # on the loft at EYE_T / EYE_OFF
    head_len=BUILDER_HL, head_r=(0.04, 0.05), snout_r=(0.03, 0.035), head_pitch=54, cranium=0.95, jaw=0.0,
    eye_t=EYE_T * HEAD_L / BUILDER_HL, eye_u=EYE_OFF * HEAD_L / 0.05, eye_r=0.025,
    ears="none", mane=0.0,
    tail_len=0.0,
    coat=(0.62, 0.48, 0.32), dark=(0.36, 0.27, 0.18), pale=(0.86, 0.80, 0.68),
    mane_col=MANE, shag=0.0, countershade=0.55, pattern=PATTERN,
    voxel=0.016, max_tris=4800, extra=extra, extra_details=face_details,
)

if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
