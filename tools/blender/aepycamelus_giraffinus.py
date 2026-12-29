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
TRUNK = [  # shortened 10% and deepened in round 2 (trunk length : depth 2.2, Tamura 2.1, Horsfall 1.9)
    (-0.88, 1.72, 1.44, 0.10),
    (-0.82, 1.91, 1.32, 0.17),
    (-0.71, 1.99, 1.23, 0.21),
    (-0.53, 2.04, 1.20, 0.23),
    (-0.29, 2.01, 1.21, 0.24),
    (-0.04, 1.97, 1.25, 0.24),
    (0.21, 1.94, 1.33, 0.22),
    (0.40, 1.94, 1.38, 0.21),
    (0.56, 1.94, 1.37, 0.205),
    (0.72, 1.89, 1.37, 0.185),
    (0.83, 1.79, 1.42, 0.15),
    (0.89, 1.68, 1.46, 0.10),
    (0.93, 1.58, 1.50, 0.045),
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


def camel_head(L, c, prof=None, sides=28):
    """Lofted camelid head: egg sections that follow the measured profile (HEAD unless `prof`)."""
    HL, o, F, U, X = head_frame(L)
    bm = bmesh.new()
    rings = []
    for t, ut, ub, hw, bias in (prof or HEAD):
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


# Aepycamelus's own head (2026-12-28 rework): the guanaco/Horsfall profile with a blunt, deep muzzle
# end instead of the tapering horse-like snout. Head-length units as HEAD. Measured on the guanaco
# side photo (Leona Amarga): eye 0.40 of the way from the occiput, depth 0.57 at the orbits, 0.31-0.33
# along the muzzle and at the lip pad, blunt rounded nose; across the lips 0.55 of across the orbits
# (llama face photo). HEAD / camel_head / head_pt / EYE_T / EYE_U / MOUTH above stay as they were:
# hemiauchenia_macrocephala.py (and through it oxydactylus and poebrotherium) import them.
HEAD_A = [  # (t, u top, u bottom, half width, bias)
    (-0.07, 0.10, -0.03, 0.07, 0.0),
    (0.00, 0.17, -0.13, 0.12, 0.0),
    (0.08, 0.205, -0.25, 0.155, -0.06),
    (0.18, 0.225, -0.32, 0.185, -0.10),
    (0.30, 0.235, -0.325, 0.205, -0.12),
    (0.40, 0.22, -0.30, 0.19, -0.10),
    (0.50, 0.19, -0.255, 0.145, -0.05),
    (0.62, 0.16, -0.205, 0.118, 0.0),
    (0.76, 0.14, -0.185, 0.112, 0.05),
    (0.88, 0.13, -0.19, 0.128, 0.10),
    (0.96, 0.12, -0.195, 0.138, 0.10),
    (1.01, 0.105, -0.185, 0.13, 0.08),
    (1.045, 0.075, -0.15, 0.104, 0.04),
    (1.065, 0.035, -0.09, 0.05, 0.0),
]
EYE_TA, EYE_UA = 0.39, 0.085
MOUTH_A = [(1.02, -0.105), (0.96, -0.125), (0.87, -0.135), (0.78, -0.14)]   # gape, front to corner

# Neck: lofted along a gentle S, laterally compressed (deeper than wide), flaring into a broad
# base whose front (the lower throat) swells into the chest, as on the Tamura and Horsfall
# restorations: fore-aft depth ~0.2 of head height at the root, 0.077 at mid-neck, 0.06 under the head.
NECK_A = [  # (s along the neck, half depth (fore-aft), half width, forward shift of the centre)
    (0.00, 0.34, 0.21, 0.10),
    (0.12, 0.27, 0.18, 0.075),
    (0.26, 0.20, 0.14, 0.045),
    (0.40, 0.155, 0.11, 0.02),
    (0.58, 0.125, 0.09, 0.005),
    (0.78, 0.108, 0.08, 0.0),
    (0.92, 0.104, 0.075, -0.004),
    (1.00, 0.11, 0.075, -0.01),
]


def _bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


def camel_neck(L, sides=20):
    """The lofted neck: a cubic centreline leaving the chest at ~52 deg and reaching ~72 deg under
    the head, egg sections (the crest side rounder, the throat side narrower)."""
    n0, n1 = L.neck0 - L.neck_dir * 0.12, L.head0 + L.F * 0.02
    ln = (n1 - n0).length
    d0 = Vector((0, -math.cos(math.radians(50)), math.sin(math.radians(50))))
    d1 = Vector((0, -math.cos(math.radians(74)), math.sin(math.radians(74))))
    p1, p2 = n0 + d0 * ln * 0.35, n1 - d1 * ln * 0.30
    X = Vector((1, 0, 0))
    bm = bmesh.new()
    rings = []
    n = 16
    prof = NECK_A
    for i in range(n + 1):
        t = i / n
        c = _bezier(n0, p1, p2, n1, t)
        tan = (_bezier(n0, p1, p2, n1, min(1, t + 0.01)) - _bezier(n0, p1, p2, n1, max(0, t - 0.01))).normalized()
        fwd = X.cross(tan).normalized()
        if fwd.y > 0:
            fwd = -fwd
        for j in range(len(prof) - 1):
            if prof[j][0] <= t <= prof[j + 1][0]:
                k = (t - prof[j][0]) / (prof[j + 1][0] - prof[j][0])
                k = k * k * (3 - 2 * k)
                hd, hw, sh = [prof[j][m] * (1 - k) + prof[j + 1][m] * k for m in (1, 2, 3)]
                break
        c = c + fwd * sh
        ring = []
        for m in range(sides):
            a = m / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)        # sa > 0: forward (throat), sa < 0: crest
            w = hw * (1.0 - 0.16 * max(0.0, sa) ** 2)
            ring.append(bm.verts.new(c + X * (ca * w) + fwd * (sa * hd)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for m in range(sides):
            j = (m + 1) % sides
            bm.faces.new([a[m], a[j], d[j], d[m]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def camel_neck_head(b, L):
    """The lofted neck, then the camelid head (HEAD_A): orbits bulging under a low bony brow, a deep
    jaw angle with masseter cheeks, a narrow muzzle ending in a blunt nose with a split upper lip
    and a rounded drooping lower lip, and leaf-shaped ears set high behind the eyes."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    b.add(camel_neck(L), c)
    HL = s.head_len
    hp = lambda t, w=0.0, u=0.0: head_pt(L, t, w, u)   # noqa: E731
    b.add(camel_head(L, c, HEAD_A, sides=32), c)
    for sx in (-1, 1):
        # orbit: the eye bulges a little out of the skull side; a low, broad supraorbital ridge above
        b.add(nh.ellipsoid(tuple(hp(EYE_TA, sx * 0.155, EYE_UA)), (0.05 * HL, 0.085 * HL, 0.075 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(EYE_TA - 0.03, sx * 0.12, EYE_UA + 0.07)), (0.07 * HL, 0.14 * HL, 0.045 * HL)), c)
        # masseter / cheek below and behind the eye, over the deep mandible
        b.add(nh.ellipsoid(tuple(hp(0.27, sx * 0.115, -0.17)), (0.075 * HL, 0.16 * HL, 0.12 * HL)), c)
        # split upper lip: two lobes either side of the cleft, overhanging the lower lip
        b.add(nh.ellipsoid(tuple(hp(1.0, sx * 0.058, -0.08)), (0.075 * HL, 0.075 * HL, 0.075 * HL)), c)
        # nostril wings on the blunt nose
        b.add(nh.ellipsoid(tuple(hp(0.985, sx * 0.06, 0.035)), (0.045 * HL, 0.065 * HL, 0.045 * HL)), c)
    # nape and throat latch: blend the poll and the jaw angle smoothly into the neck
    b.add(nh.ellipsoid(tuple(hp(-0.01, 0, 0.03) + L.neck_dir * 0.05), (0.12 * HL, 0.14 * HL, 0.13 * HL)), c)
    b.add(nh.ellipsoid(tuple(hp(0.07, 0, -0.21) + L.neck_dir * 0.02), (0.11 * HL, 0.16 * HL, 0.13 * HL)), c)
    # lower lip and chin: a rounded pad hanging a little behind the upper lip
    b.add(nh.ellipsoid(tuple(hp(0.95, 0, -0.185)), (0.08 * HL, 0.10 * HL, 0.06 * HL)), c)
    # ears: leaf-shaped, about 0.4 of the head long, set high behind the eyes, up and a little back
    e = 0.21
    for sx in (-1, 1):
        base = hp(0.09, sx * 0.13, 0.16)
        tip = base + Vector((sx * e * 0.38, e * 0.32, e * 0.90))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.35)), tuple(base.lerp(tip, 0.75)), tuple(tip)],
                      [e * 0.20, e * 0.26, e * 0.17, 0.006], sides=12, scale_xy=(1.0, 0.40)), c)


def camel_extra(b, L):
    """The brisket under the neck root, blending neck, chest and forelegs."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    ys = L.ys
    b.add(nh.ellipsoid((0, ys - 0.24, 1.42), (0.16, 0.17, 0.21)), c)   # brisket: the neck root flows into the chest
    # withers: fills the angle between the back and the crest of the neck (long axis tilted up forward)
    b.add(nh.ellipsoid((0, ys - 0.16, 1.90), (0.15, 0.24, 0.10), rotation=nh.Matrix.Rotation(math.radians(-40), 3, "X")), c)


def camel_face_details(mb, L, surf):
    """Crisp face marks: slit nostrils angled up and back, the gape, the cleft of the upper lip."""
    HL, o, F, U, X = head_frame(L)
    dark = (0.10, 0.07, 0.06)
    axis = lambda t, u: head_pt(L, t, 0, u)  # noqa: E731
    for sx in (-1, 1):
        # nostril: a slit from low-front-outside to high-back-inside on the nose pad
        a, _ = surf.near(head_pt(L, 1.055, sx * 0.058, 0.005))
        bpt, _ = surf.near(head_pt(L, 1.03, sx * 0.026, 0.05))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.006, 0, 0))   # a comma bowed outward
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.0025, 0.0035, 0.0015], sides=8), (0.22, 0.16, 0.13))
        # gape along the side of the muzzle
        pts = []
        for t, u in MOUTH_A:
            p, _n = surf.hit(axis(t, u), tuple(X * sx + F * 0.15))
            pts.append(p + (p - axis(t, u)).normalized() * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0025, 0.003, 0.0028, 0.0018], sides=6), dark)
    top, _ = surf.hit(axis(0.92, -0.035), tuple(F))
    low, _ = surf.hit(axis(0.92, -0.095), tuple(F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.0016, 0.002], sides=6), dark)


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
    lips = nh.smoothstep(0.84, 0.95, t) * nh.smoothstep(-0.03, -0.08, u)
    chin = nh.smoothstep(0.50, 0.80, t) * nh.smoothstep(-0.13, -0.19, u)
    brow = max(0.0, 1.0 - ((t - EYE_TA) / 0.12) ** 2 - ((u - EYE_UA - 0.06) / 0.07) ** 2) * nh.smoothstep(0.08, 0.13, w)
    return nh.lerp(c, (0.90, 0.86, 0.78), min(1.0, max(lips, chin) * 0.85 + brow * 0.3))


def _pad(L, foot, r):
    """Broad flat camelid foot pad (two toes, split at the front) plus two small toenails."""
    s = L.s
    pad = s.leg_col or s.pale
    c = foot + Vector((0, -r * 0.4, r * 0.48))
    out = []
    for sx in (-1, 1):
        out.append((nh.ellipsoid(tuple(c + Vector((sx * r * 0.55, -r * 0.2, 0))), (r * 0.95, r * 1.85, r * 0.6),
                                 subdivisions=3), pad))
        tip = c + Vector((sx * r * 0.55, -r * 1.75, -r * 0.1))
        s._claws.append((tip, Vector((sx * 0.1, -1, -0.45)).normalized(), r * 0.85))
    return out


def _limb(b, pts, radii, col, deep=1.0):
    """A leg segment chain; deep > 1 makes it deeper fore-aft than wide (as ungulate legs are)."""
    b.add(nh.tube([tuple(p) for p in pts], radii, sides=16, scale_xy=(deep, 1.0 / deep)), col)


def camel_front_leg(b, L, x, stride):
    """Upper arm hidden in the body; a thick forearm from the elbow (at chest-floor level, held
    clear of the chest) tapering to a slim knee at ~0.26 of head height, a slender cannon, a knobby
    fetlock and a long sloping pastern onto the broad pad (Tamura, Horsfall, AMNH mount)."""
    s = L.s
    col = q.colour_of(s, q.COAT)
    ys = L.ys
    foot = Vector((x, ys + stride, 0.0))
    top = Vector((x * 0.85, ys + 0.02, 1.74))
    elbow = Vector((x * 1.05, ys + 0.13, 1.22))
    carpus = Vector((x, ys + stride * 0.45 + 0.02, 0.77))
    fet = Vector((x, foot.y + 0.06, 0.15))
    toe = Vector((x, foot.y - 0.02, 0.05))
    # upper arm and shoulder fused into the chest; the forearm muscle bulges just below the elbow
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45) + Vector((0, -0.02, 0))), (0.08, 0.14, 0.30)), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.22) + Vector((0, -0.01, 0))), (0.06, 0.075, 0.17)), col)
    b.add(nh.ellipsoid(tuple(elbow + Vector((0, 0.05, 0.02))), (0.05, 0.05, 0.06)), col)   # point of the elbow
    _limb(b, [top, elbow, elbow.lerp(carpus, 0.35), elbow.lerp(carpus, 0.75), carpus, carpus.lerp(fet, 0.12),
              carpus.lerp(fet, 0.55), fet, fet.lerp(toe, 0.5), toe],
          [0.10, 0.072, 0.056, 0.042, 0.044, 0.035, 0.029, 0.036, 0.031, 0.030], col, deep=1.12)
    b.add(nh.ellipsoid(tuple(carpus + Vector((0, -0.012, 0))), (0.042, 0.045, 0.05)), col)   # knee
    for part, c in _pad(L, foot, 0.05):
        b.add(part, c)


def camel_hind_leg(b, L, x, stride):
    """A broad thigh joined to the flank down to the stifle (camelids have no free thigh), a muscular
    gaskin tapering to a prominent hock at ~0.2 of head height, slender cannon, fetlock, pad."""
    s = L.s
    col = q.colour_of(s, q.COAT)
    yh = L.yh
    foot = Vector((x, yh + stride * 0.9 - 0.04, 0.0))
    hip = Vector((x * 0.85, yh + 0.04, 1.78))
    stifle = Vector((x * 1.08, yh - 0.12 + stride * 0.15, 1.20))
    hock = Vector((x, yh + 0.13 + stride * 0.55, 0.60))
    fet = Vector((x, foot.y + 0.06, 0.15))
    toe = Vector((x, foot.y - 0.02, 0.05))
    # thigh: a long flat triangle from the rump down to the stifle at belly level
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.40) + Vector((0, 0.07, 0))), (0.10, 0.20, 0.33)), col)
    b.add(nh.ellipsoid(tuple(hip + Vector((0, 0.10, -0.05))), (0.09, 0.14, 0.16)), col)       # buttock
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.25) + Vector((0, 0.02, 0))), (0.055, 0.08, 0.17)), col)   # gaskin
    _limb(b, [hip, stifle, stifle.lerp(hock, 0.35), stifle.lerp(hock, 0.75), hock, hock.lerp(fet, 0.12),
              hock.lerp(fet, 0.55), fet, fet.lerp(toe, 0.5), toe],
          [0.11, 0.07, 0.056, 0.042, 0.042, 0.034, 0.028, 0.035, 0.031, 0.030], col, deep=1.15)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.04, 0.025))), (0.032, 0.045, 0.055)), col)   # point of the hock
    for part, c in _pad(L, foot, 0.05):
        b.add(part, c)


SPEC = q.Spec(
    name="AepycamelusGiraffinus",
    leg_f=1.22, leg_h=1.18, length=1.16, girth=(0.21, 0.30),
    stride=0.20,
    neck_len=1.25, neck_angle=60, neck_r=(0.17, 0.095),
    head_len=0.48, head_r=(0.082, 0.105), snout_r=(0.055, 0.075), head_pitch=18, lips=0.04, jaw=1.2,
    eye_t=EYE_TA, eye_u=EYE_UA / (0.105 / 0.48), eye_r=0.031, ears="none",
    tail_len=0.45, tail_r=0.03, tail_tuft=0.028, tail_droop=0.9,
    coat=(0.76, 0.60, 0.36), dark=(0.64, 0.36, 0.18), pale=(0.92, 0.86, 0.72),
    hoof_col=(0.22, 0.18, 0.15), skin=(0.50, 0.41, 0.34), shag=0.0, countershade=0.95, pattern=q.combine(q.lower_legs((0.88, 0.80, 0.64), z1=0.55, amount=0.55), face_colour), voxel=0.018, max_tris=7200,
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
