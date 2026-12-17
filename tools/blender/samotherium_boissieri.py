"""
Procedural Samotherium boissieri (Late Miocene of Samos, Greece) for map
colonies: a giraffid with a neck intermediate between the okapi and giraffe.

Long legs, a moderately long, slanting neck, a long head with a pair of long,
backward-sweeping ossicones above the eyes. Reddish-brown coat with a pale
belly and pale lower legs barred with brown (an okapi-like reconstruction
choice). Built with nh_neo_quad.py, with species-local giraffid legs (see
leg_front / leg_hind below). Dossier: tools/dossiers/animals/samotherium_boissieri.md.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/samotherium_boissieri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SamotheriumBoissieri.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402


# Giraffid legs (species-local replacement for the builder's generic ungulate legs): the muscle
# stays high on the body - the elbow and stifle sit at the belly line - and below them the
# forearm / gaskin taper into very long, slim cannons, the knee and hock about half-way down
# (okapi and giraffe skeletons; Samotherium metapodials are long, Rios et al. 2017).
def leg_front(b, L, x, stride):
    s = L.s
    r, zt, ys, gz = s.leg_r[0], s.leg_f, L.ys, s.girth[1]
    col = q.colour_of(s, q.COAT)
    top = Vector((x * 0.7, ys - r * 0.2, zt + gz * 0.55))
    elbow = Vector((x * 0.98, ys + r * 0.7, zt * 0.97))
    knee = Vector((x, ys + stride * 0.5, zt * 0.50))
    foot = Vector((x, ys + stride, 0.0))
    # one continuous limb: the shoulder and upper arm rise out of the chest, the forearm swells just
    # below the elbow and tapers to a slim knee (no separate joint balls)
    b.add(nh.tube([tuple(top), tuple(top.lerp(elbow, 0.55)), tuple(elbow), tuple(elbow.lerp(knee, 0.3)),
                   tuple(elbow.lerp(knee, 0.7)), tuple(knee)],
                  [r * 1.55, r * 1.45, r * 1.15, r * 0.95, r * 0.72, r * 0.6], sides=14), col)
    q.feet(b, L, knee, foot, r * 0.55, front=True)


def leg_hind(b, L, x, stride):
    s = L.s
    r, zt, yh, gz = s.leg_r[1], s.leg_h, L.yh, s.girth[1]
    col = q.colour_of(s, q.COAT)
    top = Vector((x * 0.6, yh + r * 0.2, zt + gz * 0.6))
    stifle = Vector((x * 1.0, yh - r * 0.9, zt * 0.98))
    hock = Vector((x, yh + r * 1.2 + stride * 0.5, zt * 0.52))
    foot = Vector((x, yh + stride * 0.7, 0.0))
    # thigh and buttock flowing down to the flank fold, then a slim gaskin slanting back to the hock
    b.add(nh.tube([tuple(top), tuple(top.lerp(stifle, 0.55) + Vector((0, r * 0.5, 0))), tuple(stifle + Vector((0, r * 0.6, 0))),
                   tuple(stifle.lerp(hock, 0.35) + Vector((0, r * 0.3, 0))), tuple(stifle.lerp(hock, 0.75)), tuple(hock)],
                  [r * 1.45, r * 1.5, r * 1.2, r * 0.9, r * 0.7, r * 0.6], sides=14), col)
    # rounded haunch over the top of the thigh, so no tube end shows above it
    b.add(nh.ellipsoid(tuple(top.lerp(stifle, 0.3) + Vector((x * 0.15, r * 0.4, 0))), (r * 1.3, r * 1.9, r * 2.6)), col)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, r * 0.3, 0))), (r * 0.5, r * 0.7, r * 0.7)), col)   # point of hock
    q.feet(b, L, hock, foot, r * 0.55, front=False)


# ---------------------------------------------------------------- head and face
# Lofted giraffid head (species-local; the builder's tube snout read as a horse-like stick).
# Profile in head-length units along the head axis (t from occiput 0 to nose 1, u up, w half
# width, bias > 0: wider at the bottom), measured on the Samotherium skull casts (NHM M33338,
# Munich) and okapi side / head-on photos: the skull is deepest at the jaw angle behind the
# eyes (0.50), the orbits bulge out at a third of its length (skull 0.36 as wide as long
# there), the nasal profile runs nearly straight to a broad, rounded grazer's muzzle (depth
# 0.27, half-width 0.10) that ends in a soft nose pad and upper lip.
HEAD = [  # (t, u top, u bottom, half width, bias)
    (-0.07, 0.08, -0.04, 0.06, 0.0),
    (0.00, 0.16, -0.16, 0.12, 0.0),
    (0.07, 0.19, -0.31, 0.16, -0.05),
    (0.16, 0.20, -0.40, 0.20, -0.08),
    (0.26, 0.195, -0.39, 0.21, -0.10),
    (0.36, 0.175, -0.33, 0.19, -0.08),
    (0.46, 0.15, -0.27, 0.125, -0.02),
    (0.58, 0.13, -0.22, 0.105, 0.03),
    (0.71, 0.115, -0.175, 0.095, 0.06),
    (0.83, 0.105, -0.165, 0.10, 0.08),
    (0.93, 0.10, -0.165, 0.11, 0.08),
    (0.99, 0.085, -0.15, 0.105, 0.06),
    (1.03, 0.05, -0.11, 0.075, 0.03),
    (1.05, 0.015, -0.06, 0.035, 0.0),
]
EYE_T, EYE_U = 0.34, 0.06          # big lateral eye a third of the way down, just under the brow
MOUTH = [(1.0, -0.085), (0.94, -0.105), (0.85, -0.115), (0.75, -0.12)]   # gape, front to corner


def head_pt(L, t, w=0.0, u=0.0):
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * (u * HL)


def head_loft(L):
    HL = L.s.head_len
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
            ring.append(bm.verts.new(head_pt(L, t, ca * w, uc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def giraffid_neck_head(b, L):
    """The builder's neck, then a lofted giraffid head: bulging orbits under a brow rim, masseter
    cheeks over a deep jaw angle, a broad rounded muzzle with nostril wings, a soft upper lip and
    a rounded chin, and big okapi-like ears set out to the sides behind the ossicones."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    HL = s.head_len
    b.add(head_loft(L), c)
    for sx in (-1, 1):
        # orbit bulging out of the skull side, with a bony rim over it
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T, sx * 0.17, EYE_U)), (0.055 * HL, 0.095 * HL, 0.085 * HL)), c)
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T - 0.01, sx * 0.155, EYE_U + 0.07)),
                           (0.04 * HL, 0.085 * HL, 0.03 * HL)), c)
        # masseter over the deep mandible, below and behind the eye
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.22, sx * 0.11, -0.17)), (0.07 * HL, 0.16 * HL, 0.13 * HL)), c)
        # nostril wings and the upper-lip lobes of a broad muzzle
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.95, sx * 0.06, 0.035)), (0.045 * HL, 0.065 * HL, 0.045 * HL)), c)
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.98, sx * 0.05, -0.06)), (0.06 * HL, 0.07 * HL, 0.06 * HL)), c)
        # ossicone pedicle: the skull rises into the base of each ossicone over the orbit
        b.add(nh.ellipsoid(tuple(head_pt(L, OSS_T, sx * OSS_S, 0.17)), (0.08 * HL, 0.10 * HL, 0.08 * HL)), c)
    # nape and throat latch blending the poll and the jaw angle into the neck
    b.add(nh.ellipsoid(tuple(head_pt(L, -0.01, 0, 0.03) + L.neck_dir * 0.04), (0.12 * HL, 0.14 * HL, 0.12 * HL)), c)
    # lower lip and chin
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.91, 0, -0.15)), (0.075 * HL, 0.10 * HL, 0.055 * HL)), c)
    # ears: large and broad (okapi: ~0.45 of the head long), set out to the sides behind the
    # ossicones, angled up and outward; a cupped leaf, widest at mid-length, round-tipped
    e = 0.50 * HL
    for sx in (-1, 1):
        base = head_pt(L, 0.07, sx * 0.13, 0.12)
        d = Vector((sx * 0.62, 0.30, 0.75)).normalized()
        tip = base + d * e
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.3)), tuple(base.lerp(tip, 0.65)), tuple(base.lerp(tip, 0.9)),
                       tuple(tip)], [e * 0.14, e * 0.30, e * 0.30, e * 0.17, 0.008], sides=12,
                      scale_xy=(0.30, 1.0)), c)


def face_details(mb, L, surf):
    """Crisp face marks: comma nostrils on the nose pad, the gape, the cleft of the upper lip."""
    X = Vector((1, 0, 0))
    dark = (0.08, 0.06, 0.05)
    axis = lambda t, u: head_pt(L, t, 0, u)  # noqa: E731
    for sx in (-1, 1):
        a, _ = surf.near(head_pt(L, 1.035, sx * 0.07, 0.0))
        bpt, _ = surf.near(head_pt(L, 1.01, sx * 0.03, 0.05))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.004, 0, 0))
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.0045, 0.006, 0.003], sides=8), dark)
        pts = []
        for t, u in MOUTH:
            p, _n = surf.hit(axis(t, u), tuple(X * sx + L.F * 0.15))
            pts.append(p + (p - axis(t, u)).normalized() * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.004, 0.005, 0.0045, 0.003], sides=6), dark)
    top, _ = surf.hit(axis(0.9, -0.03), tuple(L.F))
    low, _ = surf.hit(axis(0.9, -0.075), tuple(L.F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.0025, 0.003], sides=6), dark)


def face_colour(co, n, c, s):
    """Okapi-like face (the closest living relative; Samotherium's colour is unknown): pale cream
    cheeks, jaw and throat, a darker brown forehead and nasal bridge, a dark nose pad and lips."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if t < -0.25 or t > 1.2 or u > 0.3 or u < -0.6:
        return c
    on = nh.smoothstep(-0.12, 0.04, t)
    cream = (0.93, 0.89, 0.81)
    cheek = nh.smoothstep(0.08, -0.01, u) * nh.smoothstep(0.88, 0.76, t) * nh.smoothstep(-0.10, 0.02, t)
    # the pale reaches just past the jaw angle onto the throat, not down the neck
    # (behind the line from the occiput down to the jaw angle is neck)
    t_edge = 0.18 * (0.16 - u) / 0.56
    cheek *= nh.smoothstep(t_edge - 0.08, t_edge + 0.02, t)
    out = nh.lerp(c, cream, 0.95 * cheek)
    bridge = nh.smoothstep(0.0, 0.08, u) * nh.smoothstep(0.12, 0.06, w) * nh.smoothstep(0.1, 0.3, t)
    out = nh.lerp(out, s.dark, 0.55 * bridge)
    nose = nh.smoothstep(0.80, 0.92, t)
    out = nh.lerp(out, (0.14, 0.10, 0.08), 0.85 * nose)
    return nh.lerp(c, out, on)

OSS_T, OSS_S = 0.30, 0.10   # ossicones straight over the orbits, set wide apart

q.leg_front = leg_front
q.leg_hind = leg_hind
q.neck_head = giraffid_neck_head

SPEC = q.Spec(
    name="SamotheriumBoissieri",
    leg_f=0.90, leg_h=0.74, length=0.95, girth=(0.22, 0.27), hump=0.22, hump_y=-0.40,
    leg_r=(0.074, 0.080), leg_taper=0.5, foot="hoof", stride=0.13,
    neck_len=0.62, neck_angle=52, neck_r=(0.17, 0.09),
    head_len=0.44, head_r=(0.09, 0.10), snout_r=(0.06, 0.065), head_pitch=30,
    eye_t=EYE_T, eye_u=EYE_U / (0.10 / 0.44), eye_r=0.024, ears="none",
    tail_len=0.42, tail_r=0.025, tail_tuft=0.04, tail_droop=0.95,
    # long, simple, widely spaced ossicones rising straight from above the orbits, up and back
    horns=[dict(material="bone", t=OSS_T, s=sx * OSS_S, u=0.15, surface=False, len=0.30, r=0.031, dir=(sx * 0.30, 0.6, 0.8),
                bend=(0, 0.15, -0.05), tip=0.014, knob=0.016,
                color=(0.50, 0.31, 0.19), tip_color=(0.22, 0.15, 0.10)) for sx in (-1, 1)],
    coat=(0.55, 0.33, 0.20), dark=(0.33, 0.19, 0.11), pale=(0.85, 0.78, 0.66),
    pattern=q.combine(q.lower_legs((0.86, 0.80, 0.70), z1=0.5, amount=0.85),
                      q.leg_bands((0.35, 0.22, 0.14), freq=26, amount=0.6, z1=0.5), face_colour),
    shag=0.0, voxel=0.017, max_tris=6500, extra_details=face_details,
)
_L = q.Layout(SPEC)

if __name__ == "__main__":
    q.main(SPEC)
