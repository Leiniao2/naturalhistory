"""
Procedural Aepycamelus giraffinus (Middle-Late Miocene of North America) for
map colonies: the "giraffe camel".

A humpless camel with enormously long, slender legs and a long neck rising at
about 60 degrees that put its small head about 3 m above the ground, where it
browsed on trees. The trunk is a full camel trunk (about 0.6 of head height
long, deep-chested, tucked-up flank), not a giraffe's short sloping one; the
back is nearly level. Elbow and stifle sit at the same height (Wikipedia /
AMNH mount); long metapodials put the carpus and hock low. Broad padded
two-toed feet with small nails, a thin hanging tail, a long llama-like head
held near horizontal with short pointed ears. Tawny coat, rufous back, pale
belly and inner legs (inferred from living camelids and the restorations; see
tools/dossiers/animals/aepycamelus_giraffinus.md).

Built with nh_neo_quad.py (neck, head, tail, eyes, colouring); the trunk and
legs are this script's own (camel_trunk, camel_front_leg, camel_hind_leg),
swapped in for the builder's generic parts in this process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aepycamelus_giraffinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AepycamelusGiraffinus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# Trunk stations: (y, z top, z bottom, half width), shoulders at y = -length/2. Measured from the
# Harder and N. Tamura restorations scaled to a ~2.9 m head height: withers ~1.9 m, chest floor
# ~1.2 m behind the elbows, flank tucked up to ~1.4 m in front of the stifle, level back.
TRUNK = [
    (-0.95, 1.62, 1.44, 0.08),
    (-0.88, 1.76, 1.31, 0.15),
    (-0.76, 1.87, 1.23, 0.195),
    (-0.56, 1.91, 1.20, 0.215),
    (-0.30, 1.88, 1.21, 0.225),
    (-0.02, 1.85, 1.26, 0.225),
    (0.26, 1.84, 1.35, 0.205),
    (0.46, 1.85, 1.40, 0.195),
    (0.64, 1.84, 1.38, 0.19),
    (0.80, 1.78, 1.38, 0.17),
    (0.91, 1.67, 1.43, 0.125),
    (0.96, 1.56, 1.48, 0.06),
]


def camel_trunk(b, L):
    """Lofted egg-section trunk: deep, narrow-topped rib cage, tucked flank, rounded rump."""
    c = q.colour_of(L.s, q.COAT)
    bm = bmesh.new()
    sides = 24
    rings = []
    for y, zt, zb, hw in TRUNK:
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            # egg: narrower along the spine, fullest a little below the middle of the ribs
            w = hw * (1.0 - 0.18 * max(0.0, sa) ** 1.5 + 0.04 * max(0.0, -sa))
            ring.append(bm.verts.new((ca * w, y, zc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, c)


# Head profile in head-length units along the head axis (t from occiput to nose, u up, w half width,
# bias > 0: wider at the bottom). Measured on a guanaco side photo (Leona Amarga, Commons) and Horsfall's
# Procamelus elrodi head: depth at the orbits 0.55, at mid-muzzle 0.32, at the lips 0.30; forehead
# highest just behind the eyes with a slight dish in front of them; deep rounded jaw angle; narrow muzzle
# swelling into the lip pad; skull 0.38 as wide as long across the orbits.
HEAD = [  # (t, u top, u bottom, half width, bias)
    (-0.06, 0.10, -0.02, 0.07, 0.0),
    (0.00, 0.19, -0.13, 0.13, 0.0),
    (0.06, 0.19, -0.24, 0.16, -0.05),
    (0.14, 0.215, -0.31, 0.18, -0.10),
    (0.25, 0.225, -0.33, 0.20, -0.12),
    (0.36, 0.20, -0.31, 0.165, -0.10),
    (0.46, 0.17, -0.27, 0.12, -0.04),
    (0.58, 0.145, -0.23, 0.095, 0.02),
    (0.72, 0.125, -0.205, 0.088, 0.06),
    (0.84, 0.115, -0.195, 0.095, 0.10),
    (0.93, 0.11, -0.19, 0.105, 0.10),
    (0.99, 0.095, -0.175, 0.10, 0.08),
    (1.03, 0.06, -0.13, 0.07, 0.04),
    (1.05, 0.02, -0.07, 0.035, 0.0),
]
EYE_T, EYE_U = 0.33, 0.07          # eye: a third of the way from the occiput, high on the side
MOUTH = [(1.0, -0.095), (0.94, -0.115), (0.85, -0.125), (0.76, -0.13)]   # gape, front to corner


def head_frame(L):
    s = L.s
    HL = s.head_len
    o = L.hb
    return HL, o, L.F, L.U, Vector((1, 0, 0))


def head_pt(L, t, w=0.0, u=0.0):
    HL, o, F, U, X = head_frame(L)
    return o + F * (t * HL) + X * (w * HL) + U * (u * HL)


def camel_head(L, c):
    """Lofted camelid head: egg sections that follow the measured profile."""
    HL, o, F, U, X = head_frame(L)
    bm = bmesh.new()
    sides = 28
    rings = []
    for t, ut, ub, hw, bias in HEAD:
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - bias * sa) * (1.0 - 0.10 * max(0.0, sa) ** 2)
            ring.append(bm.verts.new(o + F * (t * HL) + X * (ca * w * HL) + U * ((uc + sa * hh) * HL)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def camel_neck_head(b, L):
    """The builder's neck, then this script's camelid head: bulging orbits under a bony brow, a
    deep jaw angle with masseter cheeks, a narrow muzzle ending in a split upper lip and a
    rounded drooping lower lip, and leaf-shaped ears set high behind the eyes."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    HL = s.head_len
    b.add(camel_head(L, c), c)
    for sx in (-1, 1):
        # orbit: the eye bulges out of the skull side under a bony supraorbital rim
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T, sx * 0.15, EYE_U)), (0.05 * HL, 0.08 * HL, 0.075 * HL)), c)
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T - 0.01, sx * 0.14, EYE_U + 0.065)),
                           (0.035 * HL, 0.08 * HL, 0.025 * HL)), c)
        # masseter / cheek below and behind the eye, over the deep mandible
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.24, sx * 0.105, -0.17)), (0.07 * HL, 0.15 * HL, 0.12 * HL)), c)
        # split upper lip: two lobes either side of the cleft
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.99, sx * 0.045, -0.06)), (0.06 * HL, 0.065 * HL, 0.065 * HL)), c)
        # nostril wings
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.955, sx * 0.055, 0.04)), (0.04 * HL, 0.06 * HL, 0.04 * HL)), c)
    # nape and throat latch: blend the poll and the jaw angle smoothly into the neck
    b.add(nh.ellipsoid(tuple(head_pt(L, -0.01, 0, 0.04) + L.neck_dir * 0.05), (0.12 * HL, 0.14 * HL, 0.13 * HL)), c)
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.06, 0, -0.20) + L.neck_dir * 0.02), (0.11 * HL, 0.16 * HL, 0.13 * HL)), c)
    # lower lip and chin: a rounded pad hanging a little behind the upper lip
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.92, 0, -0.165)), (0.08 * HL, 0.10 * HL, 0.06 * HL)), c)
    # ears: leaf-shaped, about 0.4 of the head long, set high behind the eyes, up and a little back
    e = 0.19
    for sx in (-1, 1):
        base = head_pt(L, 0.07, sx * 0.13, 0.15)
        tip = base + Vector((sx * e * 0.40, e * 0.30, e * 0.90))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.35)), tuple(base.lerp(tip, 0.75)), tuple(tip)],
                      [e * 0.20, e * 0.26, e * 0.17, 0.006], sides=12, scale_xy=(1.0, 0.40)), c)


def camel_extra(b, L):
    """Deep neck root blending into the chest."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    b.add(nh.ellipsoid(tuple(L.neck0 + L.neck_dir * 0.16 + Vector((0, 0.02, -0.03))), (0.14, 0.17, 0.24)), c)


def camel_face_details(mb, L, surf):
    """Crisp face marks: slit nostrils angled up and back, the gape, the cleft of the upper lip."""
    HL, o, F, U, X = head_frame(L)
    dark = (0.10, 0.07, 0.06)
    axis = lambda t, u: head_pt(L, t, 0, u)  # noqa: E731
    for sx in (-1, 1):
        # nostril: a slit from low-front-outside to high-back-inside on the nose pad
        a, _ = surf.near(head_pt(L, 1.035, sx * 0.06, -0.005))
        bpt, _ = surf.near(head_pt(L, 1.02, sx * 0.022, 0.05))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.006, 0, 0))   # a comma bowed outward
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.004, 0.0055, 0.0025], sides=8), (0.16, 0.12, 0.10))
        # gape along the side of the muzzle
        pts = []
        for t, u in MOUTH:
            p, _n = surf.hit(axis(t, u), tuple(X * sx + F * 0.15))
            pts.append(p + (p - axis(t, u)).normalized() * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.004, 0.005, 0.0045, 0.003], sides=6), dark)
    top, _ = surf.hit(axis(0.9, -0.03), tuple(F))
    low, _ = surf.hit(axis(0.9, -0.085), tuple(F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.0025, 0.003], sides=6), dark)


def face_colour(co, n, c, s):
    """Guanaco-like face: grey-brown muzzle and face, whitish lips, chin and brow patch."""
    L = _L
    HL, o, F, U, X = head_frame(L)
    d = Vector(co) - o
    t, u, w = d.dot(F) / HL, d.dot(U) / HL, abs(d.x) / HL
    if t < -0.1 or t > 1.2 or abs(u) > 0.45:
        return c
    k = nh.smoothstep(0.02, 0.2, t)
    c = nh.lerp(c, (0.44, 0.36, 0.30), 0.65 * k * nh.smoothstep(-0.25, 0.0, u))
    lips = nh.smoothstep(0.80, 0.92, t) * nh.smoothstep(-0.02, -0.07, u)
    chin = nh.smoothstep(0.45, 0.75, t) * nh.smoothstep(-0.15, -0.21, u)
    brow = max(0.0, 1.0 - ((t - EYE_T) / 0.09) ** 2 - ((u - EYE_U - 0.07) / 0.045) ** 2) * nh.smoothstep(0.08, 0.13, w)
    return nh.lerp(c, (0.90, 0.86, 0.78), min(1.0, max(lips, chin) * 0.85 + brow * 0.6))


def _pad(L, foot, r):
    """Broad flat camelid foot pad plus two small toenails at the front."""
    s = L.s
    pad = s.leg_col or s.pale
    c = foot + Vector((0, -r * 0.4, r * 0.48))
    out = [(nh.ellipsoid(tuple(c), (r * 1.45, r * 1.9, r * 0.6), subdivisions=3), pad)]
    for sx in (-1, 1):
        tip = c + Vector((sx * r * 0.5, -r * 1.7, -r * 0.15))
        s._claws.append((tip, Vector((sx * 0.15, -1, -0.4)).normalized(), r * 0.85))
    return out


def camel_front_leg(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    ys = L.ys
    foot = Vector((x, ys + stride, 0.0))
    top = Vector((x * 0.8, ys + 0.04, 1.72))
    elbow = Vector((x * 1.02, ys + 0.12, 1.24))
    carpus = Vector((x, ys + stride * 0.45 + 0.02, 0.78))
    fet = Vector((x, foot.y + 0.05, 0.14))
    toe = Vector((x, foot.y - 0.03, 0.05))
    # shoulder / upper arm mass fused into the chest, forearm muscle tapering to a slim knee
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45) + Vector((0, 0.01, 0))), (0.075, 0.13, 0.30)), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.25)), (0.055, 0.065, 0.16)), col)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.5)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [0.10, 0.068, 0.046, 0.042, 0.031, 0.040, 0.034], sides=12), col)
    for part, c in _pad(L, foot, 0.05):
        b.add(part, c)


def camel_hind_leg(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    yh = L.yh
    foot = Vector((x, yh + stride * 0.9 - 0.04, 0.0))
    hip = Vector((x * 0.8, yh + 0.04, 1.72))
    stifle = Vector((x * 1.06, yh - 0.12 + stride * 0.15, 1.22))
    hock = Vector((x, yh + 0.12 + stride * 0.55, 0.60))
    fet = Vector((x, foot.y + 0.05, 0.14))
    toe = Vector((x, foot.y - 0.03, 0.05))
    # thigh: a long flat triangle from the rump down to the stifle at belly level, slim gaskin
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((0, 0.06, 0))), (0.085, 0.17, 0.32)), col)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.28) + Vector((0, 0.015, 0))), (0.05, 0.07, 0.16)), col)
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [0.11, 0.066, 0.046, 0.042, 0.030, 0.040, 0.034], sides=12), col)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.035, 0.02))), (0.032, 0.04, 0.05)), col)   # point of the hock
    for part, c in _pad(L, foot, 0.05):
        b.add(part, c)


SPEC = q.Spec(
    name="AepycamelusGiraffinus",
    leg_f=1.22, leg_h=1.18, length=1.28, girth=(0.21, 0.30),
    stride=0.20,
    neck_len=1.25, neck_angle=60, neck_r=(0.17, 0.095),
    head_len=0.48, head_r=(0.082, 0.105), snout_r=(0.055, 0.075), head_pitch=18, lips=0.04, jaw=1.2,
    eye_t=EYE_T, eye_u=EYE_U / (0.105 / 0.48), eye_r=0.024, ears="none",
    tail_len=0.45, tail_r=0.03, tail_tuft=0.028, tail_droop=0.9,
    coat=(0.76, 0.60, 0.36), dark=(0.64, 0.36, 0.18), pale=(0.92, 0.86, 0.72),
    hoof_col=(0.22, 0.18, 0.15), shag=0.0, countershade=0.95, pattern=q.combine(q.lower_legs((0.88, 0.80, 0.64), z1=0.55, amount=0.55), face_colour), voxel=0.018, max_tris=7600,
    extra=camel_extra, extra_details=camel_face_details,
)
_L = q.Layout(SPEC)

# species-specific body parts (this process only; the shared builder is unchanged)
q.torso = camel_trunk
q.leg_front = camel_front_leg
q.leg_hind = camel_hind_leg
q.neck_head = camel_neck_head

if __name__ == "__main__":
    q.main(SPEC)
