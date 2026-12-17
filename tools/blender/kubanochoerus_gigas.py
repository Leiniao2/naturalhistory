"""
Procedural Kubanochoerus gigas (Middle Miocene of Eurasia) for map colonies:
a giant, long-legged forest pig.

A pig the size of a small horse, with long legs, a long head and snout, big
outward-flaring tusks and, in males, a single horn on the forehead used in
head-butting fights. Bristly dark brown coat with a mane along the back.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kubanochoerus_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KubanochoerusGigas.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

# ---------------------------------------------------------------- face (custom head, this script only)
# Head profile in head-length units along the head axis (t from occiput to the nose disc, u up, w half
# width, bias > 0: wider at the bottom). From the NMNS K. gigas skull (lateral), the A6 and 3D life
# restorations (side / three-quarter) and Hylochoerus / Sus faces for the soft parts: a deep skull at the
# back (depth ~0.6 HL at the jaw angle), broad cheeks (~0.5 HL across), a nearly straight dorsal line
# from the horn boss to the nose, a long snout of almost even depth (~0.26 HL) ending in a flat, round
# rhinarium disc facing forward; the chin ends behind the disc.
HEAD = [  # (t, u top, u bottom, half width, bias)
    (-0.08, 0.14, -0.08, 0.12, 0.0),
    (0.00, 0.25, -0.20, 0.19, 0.0),
    (0.10, 0.29, -0.30, 0.225, -0.08),
    (0.20, 0.285, -0.32, 0.245, -0.12),
    (0.30, 0.25, -0.28, 0.225, -0.10),
    (0.40, 0.21, -0.23, 0.18, -0.05),
    (0.52, 0.175, -0.19, 0.15, 0.0),
    (0.64, 0.155, -0.17, 0.134, 0.02),
    (0.76, 0.145, -0.16, 0.128, 0.03),
    (0.86, 0.14, -0.155, 0.13, 0.03),
    (0.94, 0.138, -0.145, 0.134, 0.02),
    (0.99, 0.134, -0.134, 0.134, 0.0),
    (1.015, 0.126, -0.122, 0.126, 0.0),
    (1.03, 0.112, -0.108, 0.112, 0.0),
]
EYE_T, EYE_U = 0.33, 0.12          # small eye high on the side, under the brow and the supraorbital horn
MOUTH = [(0.97, -0.105), (0.90, -0.125), (0.80, -0.135), (0.70, -0.14), (0.60, -0.15), (0.53, -0.15)]


def head_pt(L, t, w=0.0, u=0.0):
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * (u * HL)


def lofted_head(L):
    HL, o, F, U, X = L.s.head_len, L.hb, L.F, L.U, Vector((1, 0, 0))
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


def pig_neck_head(b, L):
    """The builder's neck, then this script's suid head: deep skull with broad cheeks, a bony brow
    over each small high eye, a boss under the frontal horn, a long even snout ending in a flat
    nose disc, flared lips round the upper canines, a short chin and upright leaf-shaped ears."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    HL = s.head_len
    b.add(lofted_head(L), c)
    for sx in (-1, 1):
        # brow ridge over the eye (carries the small supraorbital horn)
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T - 0.01, sx * 0.15, EYE_U + 0.07)),
                           (0.055 * HL, 0.11 * HL, 0.03 * HL)), c)
        # masseter / cheek pad below and behind the eye
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.24, sx * 0.17, -0.12)), (0.08 * HL, 0.15 * HL, 0.12 * HL)), c)
        # lip flange round the upper canine
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.80, sx * 0.105, -0.09)), (0.045 * HL, 0.09 * HL, 0.055 * HL)), c)
    # frontal boss under the horn
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.33, 0, 0.20)), (0.10 * HL, 0.12 * HL, 0.07 * HL)), c)
    # nape and throat: blend the poll and the jaw angle into the neck
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.0, 0, 0.05) + L.neck_dir * 0.03), (0.17 * HL, 0.14 * HL, 0.17 * HL)), c)
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.10, 0, -0.22) + L.neck_dir * 0.02), (0.16 * HL, 0.16 * HL, 0.14 * HL)), c)
    # chin / lower lip, ending behind the disc
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.86, 0, -0.135)), (0.08 * HL, 0.09 * HL, 0.035 * HL)), c)
    # ears: upright, pointed leaves ~0.24 HL, set high at the back of the skull, tilted out and back
    e = 0.32 * HL
    for sx in (-1, 1):
        base = head_pt(L, 0.05, sx * 0.15, 0.24)
        tip = base + Vector((sx * e * 0.45, e * 0.22, e * 0.85))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.3)), tuple(base.lerp(tip, 0.7)), tuple(tip)],
                      [e * 0.26, e * 0.32, e * 0.19, 0.006], sides=12, scale_xy=(0.72, 1.0)), c)


def face_details(mb, L, surf):
    """Crisp face marks: nostrils in the nose disc and the long gape."""
    dark = (0.07, 0.05, 0.05)
    HL = L.s.head_len
    # the rhinarium: a flat, slightly oval disc with a bevelled rim, facing forward
    disc = (0.33, 0.25, 0.24)
    mb.add(nh.tube([tuple(head_pt(L, t)) for t in (0.95, 1.02, 1.045, 1.055)],
                   [r * HL for r in (0.126, 0.132, 0.130, 0.117)], sides=24, scale_xy=(1.04, 0.96)), disc)
    for sx in (-1, 1):
        p = head_pt(L, 1.052, sx * 0.047, 0.0)
        mb.add(nh.ellipsoid(tuple(p), (0.018 * HL, 0.012 * HL, 0.032 * HL), subdivisions=2), dark)
        pts = []
        for t, u in MOUTH:
            hw = next(r[3] for r in HEAD if r[0] >= t)
            q_, nrm = surf.near(head_pt(L, t, sx * hw * 0.95, u))
            pts.append(q_ + nrm * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.003, 0.004, 0.0045, 0.004, 0.0035, 0.002], sides=6), dark)


def face_colour(co, n, c, s):
    """Darker grey-pink skin on the nose disc, a slightly darker snout."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u = d.dot(L.F) / HL, d.dot(L.U) / HL
    if t < 0.4 or t > 1.2 or abs(u) > 0.4:
        return c
    c = nh.lerp(c, s.dark, 0.35 * nh.smoothstep(0.5, 0.9, t))
    return nh.lerp(c, (0.36, 0.28, 0.26), 0.9 * nh.smoothstep(1.0, 1.02, t))

SPEC = q.Spec(
    name="KubanochoerusGigas",
    # adult male; shoulder ~1.0 m, head+body ~2.1 m, belly clearance ~0.47 of shoulder height
    leg_f=0.46, leg_h=0.47, length=0.92, girth=(0.235, 0.27), belly=1.18,
    hump=0.04, hump_y=-0.42,
    leg_r=(0.068, 0.071), leg_taper=0.50, foot="hoof", foot_r=1.1, stride=0.12,
    neck_len=0.10, neck_angle=8, neck_r=(0.22, 0.20),
    # long wedge-shaped pig skull (~0.27 of head+body), carried low
    head_len=0.56, head_r=(0.13, 0.19), snout_r=(0.068, 0.062), head_pitch=24, jaw=1.35, cranium=1.1,
    eye_t=EYE_T, eye_u=EYE_U / (0.19 / 0.56), eye_r=0.022,
    ears="none",
    tail_len=0.30, tail_r=0.020, tail_tuft=0.03, tail_droop=0.80,
    mane=0.0,
    horns=[
        # the male's frontal horn: on the forehead just in front of the orbits, aimed forward-up
        dict(t=0.33, s=0, u=0.30, len=0.17, r=0.042, dir=(0, -1.0, 0.42), bend=(0, 0, 0.18), tip=0.012,
             material="bone", color=(0.56, 0.50, 0.42)),
    ] + [
        # small supraorbital horns above each eye
        dict(t=0.30, s=sx * 0.13, u=0.24, len=0.045, r=0.018, dir=(sx * 0.7, -0.3, 0.7), tip=0.006,
             material="bone", color=(0.56, 0.50, 0.42))
        for sx in (-1, 1)],
    # upper canines flaring out and up from the sides of the snout
    tusks=[dict(t=0.80, s=sx * 0.10, u=-0.09, dir=(sx * 0.85, -0.35, 0.35), len=0.10, r=0.017, tip=0.004,
                bend=(-sx * 0.3, 0, 1.1)) for sx in (-1, 1)],
    coat=(0.40, 0.34, 0.28), dark=(0.24, 0.19, 0.15), pale=(0.56, 0.49, 0.41), mane_col=(0.17, 0.13, 0.10),
    skin=(0.46, 0.36, 0.33), leg_col=(0.30, 0.25, 0.21),
    pattern=face_colour, extra_details=face_details,
    shag=0.008, voxel=0.017, max_tris=6800,
)

_L = q.Layout(SPEC)
q.neck_head = pig_neck_head   # this process only; the shared builder is unchanged

if __name__ == "__main__":
    q.main(SPEC)
