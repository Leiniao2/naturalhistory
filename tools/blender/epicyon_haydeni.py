"""
Procedural Epicyon haydeni (Late Miocene of North America, ~12.5-5 Ma) for map colonies: the
largest borophagine "bone-crushing dog", ~90 cm at the shoulder, 100-170 kg.

Proportions (tools/dossiers/animals/epicyon_haydeni.md): the LACM 7756 mount (side and
three-quarter photos) and the Commons life restoration agree on a heavy, deep-chested wolf-like
body with a nearly level back, digitigrade legs of moderate length (belly clearance ~0.45 of
shoulder height), a thick neck holding the head about at shoulder level, a medium bushy tail
held low, and above all a big, lion-like head: a broad, domed forehead, wide cheeks and a short,
deep muzzle (head ~0.2 of nose-to-rump length). Tawny coat with a greyish wash on the back,
cream throat, cheeks and belly, dark grey-brown lower legs (restoration; inferred).
Built with nh_neo_quad.py; the head is lofted from the skull profile (custom code below).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/epicyon_haydeni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EpicyonHaydeni.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# Head profile in head-axis units (fractions of head_len): t along the axis (0 = occiput,
# 1 = nose), top / bottom of the outline above / below the axis, half-width. From the Epicyon
# skulls (E. haydeni LACM mount, E. saevus UFPH 835) fleshed out as in the restoration: a domed
# forehead over the eyes, broad zygomatic arches and masseters (breadth ~0.6 L), a deep mandible,
# and a short, deep, blunt muzzle (depth ~0.30 L near the nose).
HEAD = [
    (-0.06, 0.12, -0.14, 0.15),
    (0.05, 0.25, -0.27, 0.25),
    (0.18, 0.31, -0.34, 0.32),
    (0.32, 0.34, -0.34, 0.34),
    (0.45, 0.29, -0.30, 0.27),
    (0.58, 0.21, -0.27, 0.20),
    (0.72, 0.18, -0.25, 0.18),
    (0.87, 0.165, -0.23, 0.165),
    (0.97, 0.14, -0.19, 0.15),
    (1.03, 0.09, -0.12, 0.105),
    (1.06, 0.03, -0.05, 0.05),
]

# the restoration's head is short and blunt for its depth: the profile is drawn on a shorter axis
HEAD_DEPTH = 1.22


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


def _head(L, sides=22):
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 4):
        top, bot, w = top * HEAD_DEPTH, bot * HEAD_DEPTH, w * HEAD_DEPTH
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            z = math.sin(a)
            ww = w * (1.0 - 0.22 * max(0.0, -z))   # egg section: widest over the cheeks, narrower at the jaw
            ring.append(bm.verts.new(Vector(L.h(t, math.cos(a) * ww, mid + z * hh))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def extra(b, L):
    """Lofted lion-like head, deep chest, thick neck, rounded ears, bushy tail."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    b.add(_head(L), c)
    gy, gz = s.girth
    # deep, broad chest and a little higher withers
    b.add(nh.ellipsoid((0, L.ys + 0.08, L.zf - gz * 0.10), (gy * 1.0, s.length * 0.28, gz * 1.12), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.ys + s.length * 0.12, L.zf + gz * 0.30), (gy * 0.85, s.length * 0.40, gz * 0.80),
                       subdivisions=3), c)
    for sx in (-1, 1):   # shoulder / triceps mass
        b.add(nh.ellipsoid((sx * gy * 0.52, L.ys + 0.02, L.zf + gz * 0.0), (gy * 0.50, 0.14, gz * 0.95),
                           subdivisions=3), c)
    # loins a little narrower and shallower in front of the rump
    b.add(nh.ellipsoid((0, L.yh - 0.10, L.zh + gz * 0.15), (gy * 0.88, s.length * 0.28, gz * 0.80), subdivisions=3), c)
    # thick neck, deeper below (throat)
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 + Vector((0, 0.02, -0.03))), tuple(n0.lerp(n1, 0.55)), tuple(n1 + Vector((0, 0.03, -0.02)))],
                  [s.neck_r[0] * 1.05, s.neck_r[0] * 0.92, s.neck_r[1]], sides=16, scale_xy=(0.86, 1.08)), c)
    # tail: thick at the root, bushy, held low and back with a slight upward flick at the end
    root = Vector((0, L.yh + gy * 0.70, L.zh + gz * 0.45))
    pts, rr = [root], [0.040]
    d = Vector((0, 1, 0.05)).normalized()
    for dz in (-0.35, -0.30, -0.18, -0.05, 0.10):
        d = (d + Vector((0, 0, dz))).normalized()
        pts.append(pts[-1] + d * 0.085)
    rr += [0.048, 0.060, 0.066, 0.058, 0.026]
    b.add(nh.tube([tuple(p) for p in pts], rr, sides=12, scale_xy=(0.85, 1.0)), c)
    # ears: smallish, rounded-triangular, upright, set at the back corners of the skull
    e = 0.12
    for sx in (-1, 1):
        base = Vector(L.h(0.12, sx * 0.20, 0.24))
        tip = base + Vector((sx * e * 0.30, e * 0.22, e * 0.85))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.5)), tuple(tip)], [e * 0.46, e * 0.40, e * 0.22],
                      sides=10, scale_xy=(1.0, 0.40)), c)


def mouth(color=(0.12, 0.09, 0.08)):
    """Dark lip line along the muzzle, curving up at the corner of the mouth."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.48 < t < 1.05 and abs(d.x) > 0.02:
            lip = -0.11 + 0.05 * nh.smoothstep(0.62, 0.48, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.025)
            if k > 0:
                return nh.lerp(c, color, k)
        return c
    return f


def cheeks(color, amount=0.75):
    """Cream cheeks, lips and throat (restoration)."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.25 < t < 1.06 and u < -0.03:
            return nh.lerp(c, color, amount * nh.smoothstep(-0.03, -0.12, u) * nh.smoothstep(0.25, 0.4, t))
        if co.y < L.ys and n.z < -0.1 and co.z > s.leg_f * 0.9:   # throat and fore-chest
            return nh.lerp(c, color, amount * 0.8 * nh.smoothstep(-0.1, -0.5, n.z))
        return c
    return f


def grey_saddle(color, amount=0.45):
    """Greyish wash over the neck, shoulders and back (restoration)."""
    def f(co, n, c, s):
        L = q.Layout(s)
        if n.z < 0.15 or co.y > L.yh:
            return c
        k = nh.smoothstep(0.15, 0.6, n.z) * nh.smoothstep(L.yh, L.ys, co.y)
        return nh.lerp(c, color, amount * k)
    return f


def nose_and_canines(mb, L, surf):
    p, _n = surf.hit(L.h(0.8, 0, 0.03), L.F)
    mb.add(nh.ellipsoid(tuple(p - L.F * 0.008), (0.036, 0.016, 0.024), subdivisions=2), (0.05, 0.04, 0.04))
    for sx in (-1, 1):   # upper canine tips just showing below the lip
        o = Vector(L.h(0.90, sx * 0.075, -0.06))
        lip, _n = surf.hit(o, (0, 0, -1))
        root = lip + Vector((0, 0, 0.015))
        mb.add(q.bent_tube(root, (0, -0.10, -1), 0.032, 0.011, tip_r=0.003, bend=(0, 0.2, 0)),
               nh.horn_gradient(root, root + Vector((0, 0, -0.04)), (0.82, 0.78, 0.66), (0.94, 0.92, 0.86)),
               alpha=nh.IVORY_ALPHA)


SPEC = q.Spec(
    name="EpicyonHaydeni",
    leg_f=0.44, leg_h=0.43, length=0.90, girth=(0.185, 0.24), belly=0.95,
    leg_r=(0.064, 0.056), leg_taper=0.55, foot="paw", foot_r=1.1, stride=0.14,
    neck_len=0.17, neck_angle=9, neck_r=(0.17, 0.13),
    head_len=0.37, head_r=(0.08, 0.09), snout_r=(0.035, 0.04), head_pitch=14, cranium=1.0, jaw=0.6,
    eye_t=0.47, eye_u=0.85, eye_r=0.021,
    ears="none", tail_len=0.0,
    coat=(0.64, 0.47, 0.28), dark=(0.40, 0.37, 0.32), pale=(0.86, 0.80, 0.68),
    pattern=q.combine(grey_saddle((0.48, 0.45, 0.40)), cheeks((0.86, 0.81, 0.70)),
                      q.lower_legs((0.36, 0.31, 0.26), z1=0.75, amount=0.85),
                      mouth()),
    extra=extra, extra_details=nose_and_canines,
    shag=0.006, voxel=0.016, max_tris=4200,
)

if __name__ == "__main__":
    q.main(SPEC)
