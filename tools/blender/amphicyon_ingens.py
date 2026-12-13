"""
Procedural Amphicyon ingens (Middle Miocene, Barstovian, of North America) for map colonies:
a giant "bear-dog" of about 550 kg.

Proportions from the AMNH mounted skeleton (lateral and three-quarter photos) and the
Roman Uchytel restoration (tools/dossiers/animals/amphicyon_ingens.md): a very large, deep,
wolf-like skull (about a quarter of head-body length) with a high sagittal crest and big
canines; a short, thick bear-like neck; a deep chest on long, heavy semi-plantigrade limbs
with the forelimbs the stoutest; a long, thick tail about 0.4 of head-body. Grey-brown coat
(inferred) with a darker muzzle. Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/amphicyon_ingens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AmphicyonIngens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# Head profile in head-axis units (fractions of head_len): t along the axis (0 = occiput, 1 = nose),
# top / bottom height of the outline above / below the axis, and half-width. Measured on the
# A. major skull (MNHN) and the AMNH A. ingens mount: deep at the back (sagittal crest + mandible
# angle, depth ~0.42 L), zygomatic breadth ~0.46 L behind the eyes, a nearly straight forehead-to-nose
# line and a deep, slowly tapering muzzle (depth ~0.21 L at t 0.75).
HEAD = [
    (-0.08, 0.17, -0.15, 0.15),
    (0.05, 0.27, -0.25, 0.22),
    (0.20, 0.30, -0.30, 0.27),
    (0.36, 0.27, -0.29, 0.25),
    (0.50, 0.215, -0.26, 0.19),
    (0.66, 0.165, -0.235, 0.155),
    (0.84, 0.135, -0.21, 0.135),
    (0.96, 0.10, -0.175, 0.115),
    (1.03, 0.035, -0.11, 0.07),
]


def _catmull(rows, n):
    out = []
    m = len(rows)
    for i in range(m - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, m - 1)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                                    + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(rows[-1])
    return out


def head(b, L):
    """A lofted wolf-like head with egg-shaped cross-sections (wider over the cheeks, narrowing
    into the jaw) replacing the builder's ellipsoid head, which read as a pig or hippo."""
    s = L.s
    HL = s.head_len
    sides = 22
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 4):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            z = math.sin(a)
            # egg: full width across the upper half, narrower toward the jaw
            ww = w * (1.0 - 0.22 * max(0.0, -z))
            ring.append(bm.verts.new(Vector(L.h(t, math.cos(a) * ww, mid + z * hh))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    c = q.colour_of(s, q.COAT)
    b.add(bm, c)
    # deep chest and broad shoulders tapering to a narrower waist (the builder trunk is a straight tube)
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + 0.10, L.zf - gz * 0.12), (gy * 1.12, s.length * 0.36, gz * 1.22), subdivisions=3), c)
    for sx in (-1, 1):   # shoulder / triceps mass
        b.add(nh.ellipsoid((sx * gy * 0.55, L.ys + 0.02, L.zf + gz * 0.1), (gy * 0.55, 0.16, gz * 0.95), subdivisions=3), c)
    # robust forearms: a smooth taper from the elbow to the wrist instead of the builder's cuff
    r = s.leg_r[0]
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        elbow = Vector((x, L.ys + r * 0.6, s.leg_f * 0.88))
        wrist = Vector((x, L.ys + st * 0.55, s.leg_f * 0.36))
        b.add(nh.tube([tuple(elbow + Vector((0, 0, r * 0.8))), tuple(elbow.lerp(wrist, 0.45)), tuple(wrist)],
                      [r * 1.3, r * 1.12, r * 0.8], sides=12, scale_xy=(0.9, 1.1)), c)
    # ears: medium, upright, rounded triangles set wide on the back of the skull
    e = 0.115
    for sx in (-1, 1):
        base = Vector(L.h(0.10, sx * 0.17, 0.21))
        tip = base + Vector((sx * e * 0.40, e * 0.30, e * 0.95))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.55)), tuple(tip)], [e * 0.42, e * 0.30, e * 0.08],
                      sides=10, scale_xy=(1.0, 0.42)), c)


def mouth(color=(0.10, 0.08, 0.07)):
    """Dark lip line along the side of the muzzle, curving up at the corner of the mouth."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.42 < t < 1.05 and abs(d.x) > 0.02:
            lip = -0.10 + 0.06 * nh.smoothstep(0.62, 0.40, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.03)
            if k > 0:
                return nh.lerp(c, color, k)
        return c
    return f


def nose_and_canines(mb, L, surf):
    s = L.s
    p, _n = surf.hit(L.h(0.8, 0, 0.0), L.F)
    mb.add(nh.ellipsoid(tuple(p), (0.026, 0.018, 0.02), subdivisions=2), (0.05, 0.04, 0.04))
    # upper canines: rooted inside the lip, only the lower half shows below it
    for sx in (-1, 1):
        o = Vector(L.h(0.86, sx * 0.075, -0.03))
        lip, _n = surf.hit(o, (0, 0, -1))
        root = lip + Vector((0, 0, 0.02))
        mb.add(q.bent_tube(root, (0, -0.15, -1), 0.065, 0.015, tip_r=0.003, bend=(0, 0.25, 0)),
               nh.horn_gradient(root, root + Vector((0, 0, -0.06)), (0.80, 0.76, 0.64), (0.93, 0.91, 0.85)),
               alpha=nh.IVORY_ALPHA)


SPEC = q.Spec(
    name="AmphicyonIngens",
    leg_f=0.54, leg_h=0.54, length=0.86, girth=(0.20, 0.235), belly=0.95,
    hump=0.10, hump_y=-0.42,
    leg_r=(0.088, 0.085), leg_taper=0.68, foot="plantigrade", foot_r=1.05, stride=0.14,
    neck_len=0.26, neck_angle=30, neck_r=(0.22, 0.145),
    head_len=0.52, head_r=(0.09, 0.10), snout_r=(0.04, 0.045), head_pitch=12, cranium=1.0, jaw=0.8,
    eye_t=0.42, eye_u=0.85, eye_r=0.022,
    ears="none",
    tail_len=0.98, tail_r=0.075, tail_droop=0.42,
    coat=(0.50, 0.38, 0.26), dark=(0.30, 0.21, 0.14), pale=(0.72, 0.62, 0.48),
    pattern=q.combine(q.face((0.24, 0.18, 0.14), t0=0.72, amount=0.6), mouth()),
    extra=head, extra_details=nose_and_canines,
    shag=0.009, voxel=0.017, max_tris=7300,
)

if __name__ == "__main__":
    q.main(SPEC)
