"""
Procedural Macrauchenia patachonica (Late Pleistocene of South America) for map
colonies: a litoptern, one of South America's native hoofed mammals.

Camel-like in build, with long legs ending in three-toed feet, a long neck and
a small head whose nostrils sat high between the eyes - usually reconstructed
with a short trunk or tapir-like proboscis hanging over the mouth. Short tail.
Sandy brown coat with a paler belly. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

--rest: the lying-down pose (MacraucheniaPatachonicaRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).
Stands in for a camelid in this batch (litopterns converged on a camel-like build): the camelids
in this game (camelops_hesternus.py, hemiauchenia_macrocephala.py and others) are built from
their own camelid kit with fixed, non-Layout-relative trunk/leg coordinates, so a rest pose for
them would be new pose-design work, not a flag flip. This script's own macrauchenia_neck_head
(q.neck_head override, for the proboscis) is fully Layout-relative (L.neck0/L.head0/head_pt), so
it settles down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/macrauchenia_patachonica.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/MacraucheniaPatachonica.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# Head profile in head-length units along the head axis (t from the occiput to the snout tip, u up,
# w half width, bias > 0: wider at the bottom). Measured on Iofrida's 2023 skeletal and the museum
# restorations (Bonpland museum model, Behety park statue, Walk with Beasts head): a long, horse-like
# head, deepest (0.52) over the jaw angle behind the orbits, the forehead dipping where the nasal
# opening sits on top between the eyes, a long, fairly low snout (depth 0.26 at the incisors) and a
# narrow muzzle (0.09 half width) under the short proboscis.
HEAD = [  # (t, u top, u bottom, half width, bias)
    (-0.07, 0.08, -0.04, 0.07, 0.0),
    (0.00, 0.17, -0.16, 0.13, 0.0),
    (0.08, 0.205, -0.29, 0.165, -0.06),
    (0.18, 0.225, -0.345, 0.19, -0.12),
    (0.28, 0.215, -0.34, 0.185, -0.12),
    (0.38, 0.17, -0.29, 0.15, -0.06),
    (0.50, 0.15, -0.24, 0.115, 0.0),
    (0.64, 0.135, -0.205, 0.095, 0.04),
    (0.78, 0.12, -0.175, 0.090, 0.06),
    (0.90, 0.105, -0.165, 0.092, 0.06),
    (0.98, 0.085, -0.15, 0.085, 0.04),
    (1.03, 0.045, -0.11, 0.06, 0.0),
    (1.05, 0.005, -0.06, 0.03, 0.0),
]
EYE_T, EYE_U = 0.25, 0.08            # orbit behind the tooth row, high on the side
# proboscis: from the nasal opening on the forehead, along the top of the snout, past the lips and
# hanging down a little (t, u, radius in head lengths)
PROB = [(0.36, 0.12, 0.07), (0.50, 0.14, 0.08), (0.66, 0.14, 0.085), (0.82, 0.13, 0.088),
        (0.96, 0.105, 0.088), (1.05, 0.06, 0.084), (1.11, -0.005, 0.083), (1.13, -0.07, 0.092)]
MOUTH = [(0.98, -0.125), (0.90, -0.14), (0.80, -0.15), (0.70, -0.155)]   # gape, front to corner
TRUNK_SKIN = (0.24, 0.21, 0.19)


def head_pt(L, t, w=0.0, u=0.0):
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * (u * HL)


def _loft(L, table, sides=28):
    HL = L.s.head_len
    bm = bmesh.new()
    rings = []
    for t, ut, ub, hw, bias in table:
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - bias * sa) * (1.0 - 0.10 * max(0.0, sa) ** 2)
            ring.append(bm.verts.new(L.hb + L.F * (t * HL) + Vector((ca * w * HL, 0, 0)) + L.U * ((uc + sa * hh) * HL)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def macrauchenia_neck_head(b, L):
    """The builder's neck, then this script's head: a long horse-like skull with a deep jaw and
    masseter cheeks, high eyes under a bony brow, a dip on the forehead where the nostrils open,
    a short, thick proboscis running from there along the snout and hanging past the lips, a
    rounded lower lip and chin, and rounded upright ears."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    b.add(_loft(L, HEAD), c)
    for sx in (-1, 1):
        # orbit bulge with a bony supraorbital rim over it
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T, sx * 0.15, EYE_U)), (0.06 * HL, 0.09 * HL, 0.08 * HL)), c)
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T - 0.01, sx * 0.17, EYE_U + 0.075)),
                           (0.05 * HL, 0.10 * HL, 0.032 * HL)), c)
        # jaw angle: the rounded corner of the deep mandible
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.16, sx * 0.09, -0.27)), (0.08 * HL, 0.13 * HL, 0.10 * HL)), c)
        # masseter / cheek below and in front of the eye, over the deep mandible
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.27, sx * 0.11, -0.16)), (0.075 * HL, 0.17 * HL, 0.12 * HL)), c)
    # nape and throat latch blending the head into the neck
    b.add(nh.ellipsoid(tuple(head_pt(L, -0.01, 0, 0.03) + L.neck_dir * 0.05), (0.12 * HL, 0.15 * HL, 0.13 * HL)), c)
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.06, 0, -0.20) + L.neck_dir * 0.02), (0.11 * HL, 0.16 * HL, 0.13 * HL)), c)
    # proboscis: a thick fleshy tube over the snout, rooted at the forehead
    b.add(nh.tube([tuple(head_pt(L, t, 0, u)) for t, u, _r in PROB], [r * HL for _t, _u, r in PROB], sides=16,
                  scale_xy=(1.1, 0.85)), c)
    # the nose disc at the end of the proboscis, a little swollen
    t, u, r = PROB[-1]
    b.add(nh.ellipsoid(tuple(head_pt(L, t - 0.01, 0, u - 0.01)), (r * HL * 1.25, r * HL * 0.9, r * HL * 0.75)), c)
    # lower lip and chin: a rounded pad under the hanging proboscis
    b.add(nh.ellipsoid(tuple(head_pt(L, 1.0, 0, -0.165)), (0.08 * HL, 0.11 * HL, 0.065 * HL)), c)
    # ears: rounded and upright, a quarter of the head long, set high behind the eyes
    e = 0.14
    for sx in (-1, 1):
        base = head_pt(L, 0.06, sx * 0.13, 0.17)
        tip = base + Vector((sx * e * 0.55, e * 0.25, e * 0.85))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.3)), tuple(base.lerp(tip, 0.65)), tuple(base.lerp(tip, 0.9)),
                       tuple(tip)],
                      [e * 0.24, e * 0.36, e * 0.38, e * 0.28, e * 0.10], sides=12, scale_xy=(1.0, 0.36)), c)


def macrauchenia_face_details(mb, L, surf):
    """Crisp face marks: nostrils at the end of the proboscis, wrinkle rings across it, the gape."""
    HL = L.s.head_len
    dark = (0.08, 0.06, 0.05)
    t, u, r = PROB[-1]
    tip = head_pt(L, t, 0, u)
    d = (tip - head_pt(L, *PROB[-2][:2])).normalized()
    for sx in (-1, 1):
        o = tip + Vector((sx * r * HL * 0.45, 0, 0))
        p, _n = surf.hit(o - d * 0.03, d)
        mb.add(nh.ellipsoid(tuple(p - d * 0.004), (0.011, 0.011, 0.008), subdivisions=2), dark)
    # wrinkles: thin dark arcs over the top and sides of the proboscis
    for i in range(2, len(PROB) - 2):
        for f in ((0.0,) if i < 4 else (0.0, 0.5)):   # b18: fewer, softer folds
            t0, u0, r0 = PROB[i]
            t1, u1, r1 = PROB[i + 1]
            tc, uc, rc = t0 + (t1 - t0) * f, u0 + (u1 - u0) * f, r0 + (r1 - r0) * f
            ctr = head_pt(L, tc, 0, uc)
            ax = (head_pt(L, t1, 0, u1) - head_pt(L, t0, 0, u0)).normalized()
            up = (L.U - ax * L.U.dot(ax)).normalized()
            pts = []
            for k in range(7):
                a = math.radians(-60 + k * 120 / 6)
                dirn = up * math.cos(a) + Vector((math.sin(a), 0, 0))
                p, _n = surf.hit(ctr, dirn)
                pts.append(tuple(p + (p - ctr).normalized() * 0.0015))
            mb.add(nh.tube(pts, [0.0012, 0.0018, 0.002, 0.002, 0.002, 0.0018, 0.0012], sides=4), (0.19, 0.17, 0.155))
    for sx in (-1, 1):
        pts = []
        for t, u in MOUTH:
            o = head_pt(L, t, 0, u)
            p, _n = surf.hit(o, Vector((sx, 0, 0)) + L.F * 0.1)
            pts.append(tuple(p + (p - o).normalized() * 0.0008))
        mb.add(nh.tube(pts, [0.004, 0.005, 0.0045, 0.003], sides=6), dark)


def face_colour(co, n, c, s):
    """Pale lips and chin, darker face mask toward the proboscis, pale throat."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u = d.dot(L.F) / HL, d.dot(L.U) / HL
    if t < -0.1 or t > 1.3 or abs(u) > 0.45:
        return c
    c = nh.lerp(c, (0.50, 0.38, 0.27), 0.45 * nh.smoothstep(0.15, 0.45, t) * nh.smoothstep(-0.1, 0.05, u))
    # proboscis: dark grey skin from mid-snout forward, above the lip line
    k = nh.smoothstep(0.50, 0.80, t) * nh.smoothstep(-0.10, -0.03, u) * (1.0 if u > 0.06 or t > 0.98 else
                                                                         nh.smoothstep(0.98, 1.06, t))
    c = nh.lerp(c, TRUNK_SKIN, 0.9 * k)
    # darker skin round the eye: an almond-shaped patch
    w = abs(d.x) / HL
    e = ((t - EYE_T) / 0.075) ** 2 + ((u - EYE_U) / 0.045) ** 2
    c = nh.lerp(c, (0.28, 0.20, 0.14), 0.7 * max(0.0, 1.0 - e) * nh.smoothstep(0.10, 0.15, w))
    pale = nh.smoothstep(0.55, 0.85, t) * nh.smoothstep(-0.10, -0.15, u)
    throat = nh.smoothstep(0.05, 0.35, t) * nh.smoothstep(-0.22, -0.28, u)
    return nh.lerp(c, (0.86, 0.80, 0.70), min(1.0, pale * 0.8 + throat * 0.5))

# Proportions in metres from Iofrida's 2023 skeletal (1 m scale bar) and the AMNH mount:
# nose-to-rump ~3.3 m, withers ~1.8 m, head top ~2.0 m, chest bottom ~0.93 m, trunk depth ~0.86 m,
# shoulder-to-hip joint ~1.55 m, neck carried forward at ~30-35 deg, head ~0.55 m pitched down,
# stout limbs (upper fore ~0.27 m wide), short drooping tail ~0.5 m.
REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="MacraucheniaPatachonicaRest" if REST else "MacraucheniaPatachonica",
    rest=REST,
    leg_f=0.95, leg_h=0.84, length=1.55, girth=(0.33, 0.42), belly=1.2,
    hump=0.18, hump_y=-0.30,
    leg_r=(0.115, 0.095), leg_taper=0.52, foot="hoof", foot_r=1.15, stride=0.22,
    neck_len=1.00, neck_angle=27, neck_r=(0.31, 0.13),
    head_len=0.50, head_r=(0.11, 0.14), snout_r=(0.075, 0.095), head_pitch=30, jaw=1.15,
    eye_t=EYE_T, eye_u=EYE_U / (0.14 / 0.50), eye_r=0.03, ears="none",
    tail_len=0.50, tail_r=0.05, tail_tuft=0.05, tail_droop=0.9,
    coat=(0.62, 0.48, 0.33), dark=(0.42, 0.31, 0.20), pale=(0.85, 0.77, 0.63),
    shag=0.0, voxel=0.026, max_tris=7000, pattern=face_colour,
    extra_details=macrauchenia_face_details,
)
_L = q.Layout(SPEC)

# species-specific head (this process only; the shared builder is unchanged)
q.neck_head = macrauchenia_neck_head

if __name__ == "__main__":
    q.main(SPEC)
