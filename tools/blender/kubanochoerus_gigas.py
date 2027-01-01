"""
Procedural Kubanochoerus gigas (Middle Miocene of Eurasia) for map colonies:
a giant, long-legged forest pig.

A pig the size of a small horse, with long legs, a long head and snout, big
outward-flaring tusks and, in males, a single horn on the forehead used in
head-butting fights. Bristly dark brown coat with a mane along the back.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (KubanochoerusGigasRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own head (q.neck_head=pig_neck_head) is placed through nh_neo_quad's own Layout, so
it settles down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/kubanochoerus_gigas.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/KubanochoerusGigas.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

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
    (0.52, 0.172, -0.19, 0.15, 0.0),
    (0.64, 0.150, -0.168, 0.132, 0.02),
    (0.76, 0.134, -0.150, 0.120, 0.03),
    (0.86, 0.122, -0.135, 0.114, 0.03),
    (0.94, 0.114, -0.122, 0.110, 0.02),
    (0.99, 0.108, -0.110, 0.108, 0.0),
    (1.015, 0.100, -0.100, 0.100, 0.0),
    (1.03, 0.088, -0.088, 0.088, 0.0),
]
EYE_T, EYE_U = 0.33, 0.12          # small eye high on the side, under the brow and the supraorbital horn
MOUTH = [(0.97, -0.090), (0.90, -0.105), (0.80, -0.120), (0.70, -0.14), (0.60, -0.15), (0.53, -0.15)]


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


def barrel(b, L):
    """A rounded barrel over the builder's straight trunk: widest at mid-body, so the back and flanks
    read as an egg from above and in front (A6 restoration) instead of a slab with square corners,
    and a rounder, sloping rump."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    gy, gz = s.girth
    ym = (L.ys + L.yh) * 0.5
    zm = (L.zf + L.zh) * 0.5
    b.add(nh.ellipsoid((0, ym + s.length * 0.08, zm + gz * 0.16), (gy * 1.16, s.length * 0.80, gz * 0.94), subdivisions=4), c)
    # rump rounded down toward the tail and the thighs
    b.add(nh.ellipsoid((0, L.yh + 0.02, L.zh + gz * 0.02), (gy * 1.06, s.length * 0.32, gz * 0.90), subdivisions=3), c)
    # broad shoulders blending the barrel into the neck (no waist step from above)
    b.add(nh.ellipsoid((0, L.ys - 0.04, L.zf + gz * 0.15), (gy * 1.06, s.length * 0.30, gz * 0.92), subdivisions=3), c)
    # withers, slightly higher than the croup
    b.add(nh.ellipsoid((0, L.ys - 0.02, L.zf + gz * 0.30), (gy * 0.85, s.length * 0.25, gz * 0.85), subdivisions=3), c)


def leaf_ear(mb, base, up, face, H, W, coat, inner):
    """A thin, pointed, leaf-shaped pig ear (crisp shell, slightly cupped), opening along `face`."""
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    rows, cols = 7, 6
    bm = bmesh.new()
    fr, bk = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * math.sin(math.pi * min(1.0, 0.25 + u * 0.75)) ** 0.8 * (1.0 - u) ** 0.35
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.30 * W * (1 - v * v) * (1 - u * 0.7)
            th = 0.006 + 0.012 * (1 - u)
            p = base + up * (u * H) + side * (v * w)
            rf.append(bm.verts.new(p - face * cup))
            rb.append(bm.verts.new(p - face * (cup + th)))
        fr.append(rf)
        bk.append(rb)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([fr[i][j], fr[i + 1][j], fr[i + 1][j + 1], fr[i][j + 1]])
            bm.faces.new([bk[i][j], bk[i][j + 1], bk[i + 1][j + 1], bk[i + 1][j]])
        for j in (0, cols):
            q4 = [fr[i][j], bk[i][j], bk[i + 1][j], fr[i + 1][j]]
            bm.faces.new(q4 if j == 0 else list(reversed(q4)))
    for j in range(cols):
        bm.faces.new([fr[rows][j], fr[rows][j + 1], bk[rows][j + 1], bk[rows][j]])
        bm.faces.new([fr[0][j], bk[0][j], bk[0][j + 1], fr[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, lambda co, n: inner if Vector(n).dot(face) > 0.3 else coat)


def face_details(mb, L, surf):
    """Crisp face marks: leaf ears, nostrils in the nose disc and the long gape."""
    dark = (0.07, 0.05, 0.05)
    HL = L.s.head_len
    coat = q.colour_of(L.s, q.COAT)
    for sx in (-1, 1):
        # upright pointed leaves ~0.3 HL, set high at the back of the skull, tilted out, opening forward-out
        base, _n = surf.near(head_pt(L, 0.06, sx * 0.14, 0.24))
        leaf_ear(mb, base - Vector((0, 0, 0.01)), Vector((sx * 0.45, 0.25, 1.0)).normalized(),
                 Vector((sx * 0.5, -1.0, 0.1)), 0.30 * HL, 0.085 * HL, coat, (0.36, 0.27, 0.24))
    # the rhinarium: a flat, slightly oval disc with a bevelled rim, facing forward
    disc = (0.33, 0.25, 0.24)
    mb.add(nh.tube([tuple(head_pt(L, t)) for t in (0.95, 1.02, 1.045, 1.055)],
                   [r * HL for r in (0.104, 0.110, 0.108, 0.096)], sides=24, scale_xy=(1.04, 0.96)), disc)
    for sx in (-1, 1):
        p = head_pt(L, 1.052, sx * 0.040, 0.0)
        mb.add(nh.ellipsoid(tuple(p), (0.018 * HL, 0.012 * HL, 0.032 * HL), subdivisions=2), dark)
        pts = []
        for t, u in MOUTH:
            hw = next(r[3] for r in HEAD if r[0] >= t)
            q_, nrm = surf.near(head_pt(L, t, sx * hw * 0.95, u))
            pts.append(q_ + nrm * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.003, 0.004, 0.0045, 0.004, 0.0035, 0.002], sides=6), dark)


def face_colour(co, n, c, s):
    """Darker grey-pink skin on the nose disc, a slightly darker snout."""
    L = q.Layout(s)   # rebuilt from this call's own spec (rs under REST), not a stale cached one
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u = d.dot(L.F) / HL, d.dot(L.U) / HL
    if t < 0.4 or t > 1.2 or abs(u) > 0.4:
        return c
    c = nh.lerp(c, s.dark, 0.35 * nh.smoothstep(0.5, 0.9, t))
    return nh.lerp(c, (0.36, 0.28, 0.26), 0.9 * nh.smoothstep(1.0, 1.02, t))

SPEC = q.Spec(
    name="KubanochoerusGigasRest" if REST else "KubanochoerusGigas",
    rest=REST,
    # adult male; shoulder ~1.0 m, head+body ~2.1 m, belly clearance ~0.47 of shoulder height
    leg_f=0.53, leg_h=0.54, length=0.92, girth=(0.235, 0.26), belly=1.0,
    hump=0.04, hump_y=-0.42,
    leg_r=(0.068, 0.071), leg_taper=0.50, foot="hoof", foot_r=1.1, stride=0.12,
    neck_len=0.12, neck_angle=-6, neck_r=(0.22, 0.20),
    # long wedge-shaped pig skull (~0.27 of head+body), carried low
    head_len=0.56, head_r=(0.13, 0.19), snout_r=(0.068, 0.062), head_pitch=30, jaw=1.35, cranium=1.1,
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
    pattern=face_colour, extra=barrel, extra_details=face_details,
    shag=0.008, voxel=0.017, max_tris=6800,
)

q.neck_head = pig_neck_head   # this process only; the shared builder is unchanged

if __name__ == "__main__":
    q.main(SPEC)
