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

--rest: the resting pose (EpicyonHaydeniRest.fbx, species.json restModel) - a sprawled lie, free
from canis_lupus.py's canid kit the same way aenocyon_dirus.py gets it (install() always wires in
kit_front_leg_rest/kit_hind_leg_rest/kit_tail_rest, and canis_lupus.py's own REST/DROP read
sys.argv at import time, picking up this script's --rest too): just this script's own rest=REST.

Usage:
  blender --background --python tools/blender/epicyon_haydeni.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/EpicyonHaydeni.fbx (--rest: EpicyonHaydeniRest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
import copy  # noqa: E402
import canis_lupus as cl  # noqa: E402  (canid kit body; nothing changes until install())

REST = "--rest" in sys.argv   # sprawled lying pose (…Rest.fbx), opt-in: default behaviour unchanged


# Head in head-axis units (fractions of head_len): t along the axis (0 = occiput, 1 = nose),
# top / bottom of the outline above / below the axis, half-width, superellipse exponent n (2 =
# ellipse, larger = squarer: the muzzle is a rounded box with near-vertical sides), and how much
# the half-width narrows toward the top (kt) and the bottom (kb) of the section. From the Epicyon
# skulls (E. haydeni LACM mount, E. saevus UFPH 835, Borophagus) fleshed out as in the
# restoration and on the spotted hyena / grey wolf face photos: broad zygomatic arches and
# masseters (the head's widest point, below the ears), a high domed forehead that drops in a
# short stop in front of the eyes, a straight, short, deep, blunt muzzle with a square front
# under a wide nose pad, and an upper lip that overhangs a narrower lower jaw.
SKULL = [
    (-0.06, 0.17, -0.18, 0.19, 2.0, 0.20, 0.20),
    (0.05, 0.32, -0.33, 0.33, 2.0, 0.30, 0.25),
    (0.18, 0.40, -0.37, 0.41, 2.0, 0.34, 0.25),
    (0.32, 0.43, -0.34, 0.42, 2.1, 0.36, 0.30),
    (0.45, 0.40, -0.28, 0.35, 2.2, 0.38, 0.28),
    (0.55, 0.31, -0.24, 0.26, 2.4, 0.32, 0.15),
    (0.63, 0.225, -0.22, 0.20, 2.7, 0.20, 0.06),
    (0.76, 0.195, -0.205, 0.18, 2.9, 0.16, 0.02),
    (0.88, 0.175, -0.18, 0.17, 3.0, 0.16, 0.0),
    (0.97, 0.155, -0.145, 0.16, 3.0, 0.16, 0.0),
    (1.02, 0.125, -0.10, 0.14, 2.9, 0.16, 0.0),
    (1.05, 0.08, -0.05, 0.095, 2.5, 0.12, 0.0),
]
# lower jaw: deep below the cheek, narrower than the upper lip, the chin set back behind the nose
JAW = [
    (0.20, -0.06, -0.38, 0.21, 2.0, 0.20, 0.35),
    (0.38, -0.12, -0.35, 0.155, 2.2, 0.10, 0.35),
    (0.56, -0.15, -0.30, 0.14, 2.4, 0.05, 0.30),
    (0.74, -0.16, -0.26, 0.12, 2.4, 0.0, 0.30),
    (0.86, -0.15, -0.23, 0.105, 2.4, 0.0, 0.30),
    (0.92, -0.15, -0.205, 0.08, 2.2, 0.0, 0.3),
    (0.95, -0.155, -0.18, 0.04, 2.0, 0.0, 0.3),
]
EAR_COL = (0.50, 0.36, 0.22)      # back of the ear, a little darker than the coat
EAR_IN = (0.84, 0.78, 0.66)       # cream fur inside (restoration)
NOSE = (0.05, 0.04, 0.04)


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


def _sgnpow(x, e):
    return math.copysign(abs(x) ** e, x)


def _loft(L, rows, sides=28, steps=4):
    bm = bmesh.new()
    rings = []
    for t, top, bot, w, n, kt, kb in _catmull(rows, steps):
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            zz = _sgnpow(math.sin(a), 2.0 / n)
            cc = _sgnpow(math.cos(a), 2.0 / n)
            ww = w * (1.0 - kt * max(0.0, zz) ** 2 - kb * max(0.0, -zz) ** 2)
            u = top * zz if zz > 0 else -bot * zz
            ring.append(bm.verts.new(Vector(L.h(t, cc * ww, u))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _head(b, L, c):
    HL = L.s.head_len
    b.add(_loft(L, SKULL), c)
    b.add(_loft(L, JAW, sides=20), c)
    for sx in (-1, 1):
        # zygomatic arch / masseter bulge: the widest point of the face, below and behind the eye
        b.add(nh.ellipsoid(L.h(0.38, sx * 0.29, 0.04), (HL * 0.10, HL * 0.18, HL * 0.12), subdivisions=3), c)


def extra(b, L):
    """Lofted lion-like head, deep chest, thick neck, rounded ears, bushy tail."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    _head(b, L, c)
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



def mouth(color=(0.07, 0.05, 0.045)):
    """Dark lip line along the muzzle, curving up at the corner of the mouth."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.46 < t < 1.05 and abs(d.x) > 0.02:
            lip = -0.165 + 0.06 * nh.smoothstep(0.86, 1.02, t) + 0.05 * nh.smoothstep(0.60, 0.46, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.03)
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
        if 0.25 < t < 1.08 and u < 0.10:
            k = nh.smoothstep(0.08, -0.06, u + 0.12 * nh.smoothstep(0.62, 0.9, t)) * nh.smoothstep(0.25, 0.42, t)
            return nh.lerp(c, color, amount * k)
        if co.y < L.ys and n.z < -0.1 and co.z > s.leg_f * 0.9:   # throat and fore-chest
            return nh.lerp(c, color, amount * 0.8 * nh.smoothstep(-0.1, -0.5, n.z))
        return c
    return f


def eye_liner(color=(0.16, 0.12, 0.09), amount=0.85):
    """Dark almond rim of bare skin round the eye, drawn out toward the nose (wolf, hyena)."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if abs(d.x) < 0.04:
            return c
        eu = s.head_r[1] / s.head_len * s.eye_u
        dt = (t - s.eye_t) * (0.75 if t > s.eye_t else 1.0)
        r = math.hypot(dt / 1.35, u - eu)
        return nh.lerp(c, color, amount * nh.smoothstep(0.078, 0.062, r))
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


def _ear(base, up, front, H, W, D, T, sx):
    """A cupped, rounded-triangular ear shell: the concave inner side faces `front`; closed, with
    a thin rim. Returns (bmesh, colour fn)."""
    up = Vector(up).normalized()
    front = (Vector(front) - up * Vector(front).dot(up)).normalized()
    side = up.cross(front).normalized()
    nu, nv = 9, 10
    bm = bmesh.new()

    def wid(u):
        return W * max(0.0, 1.0 - u ** 2.6) ** 0.45 * (1.0 - 0.2 * u)

    fr, bk = [], []
    for i in range(nu + 1):
        u = i / nu
        rf, rb = [], []
        for j in range(nv + 1):
            v = -1.0 + 2.0 * j / nv
            cup = D * (1.0 - v * v) * (1.0 - u ** 1.6)
            p = Vector(base) + up * (u * H) + side * (v * wid(u)) - front * cup
            th = T * (0.35 + 0.65 * (1.0 - v * v)) * (1.0 - 0.5 * u)
            rf.append(bm.verts.new(p))
            rb.append(bm.verts.new(p - front * th))
        fr.append(rf)
        bk.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([fr[i][j], fr[i][j + 1], fr[i + 1][j + 1], fr[i + 1][j]])
            bm.faces.new([bk[i][j], bk[i + 1][j], bk[i + 1][j + 1], bk[i][j + 1]])
    for i in range(nu):   # rims along both edges
        for j in (0, nv):
            bm.faces.new([fr[i][j], fr[i + 1][j], bk[i + 1][j], bk[i][j]])
    for j in range(nv):   # tip and buried base
        bm.faces.new([fr[nu][j], fr[nu][j + 1], bk[nu][j + 1], bk[nu][j]])
        bm.faces.new([fr[0][j], bk[0][j], bk[0][j + 1], fr[0][j + 1]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        d = Vector(co) - Vector(base)
        u = max(0.0, d.dot(up) / H)
        v = abs(d.dot(side)) / max(wid(min(u, 0.99)), 1e-4)
        if n.dot(front) > 0.25:
            k = nh.smoothstep(0.95, 0.6, v) * nh.smoothstep(0.92, 0.7, u)
            return nh.lerp(EAR_COL, EAR_IN, k)
        return EAR_COL
    return bm, col


def face_details(mb, L, surf):
    """Wide black nose pad with nostrils, cupped ears, upper canine tips over the lip."""
    F, U, X = L.F, L.U, Vector((1, 0, 0))
    rot = Matrix((X, F, U)).transposed()
    p, _n = surf.hit(L.h(0.9, 0, 0.07), F)
    pad = p - F * 0.002
    mb.add(nh.ellipsoid(tuple(pad), (0.035, 0.018, 0.022), subdivisions=3, rotation=rot,
                       deform=lambda v: 1.0 - 0.18 * max(0.0, v.z) ** 2), NOSE)
    for sx in (-1, 1):   # nostrils: dark commas on the front of the pad
        o = pad + F * 0.013 + X * (sx * 0.015) - U * 0.005
        r2 = Matrix.Rotation(sx * 0.5, 3, F) @ rot
        mb.add(nh.ellipsoid(tuple(o), (0.010, 0.006, 0.0065), subdivisions=2, rotation=r2), (0.005, 0.004, 0.004))
    for sx in (-1, 1):   # ears
        o = Vector(L.h(0.22, sx * 0.27, 0.36))
        q0, qn = surf.near(o)
        base = q0 - qn * 0.012
        bm, col = _ear(base, (sx * 0.38, 0.22, 1.0), (sx * 0.55, -1.0, 0.05), 0.100, 0.048, 0.017, 0.008, sx)
        mb.add(bm, col)
    for sx in (-1, 1):   # upper canine tips just showing over the lower lip
        o = Vector(L.h(0.86, sx * 0.145, -0.06))
        lip, _n = surf.hit(o, (0, 0, -1))
        root = lip + Vector((0, 0, 0.012))
        mb.add(q.bent_tube(root, (0, -0.10, -1), 0.024, 0.009, tip_r=0.003, bend=(0, 0.2, 0)),
               nh.horn_gradient(root, root + Vector((0, 0, -0.035)), (0.82, 0.78, 0.66), (0.94, 0.92, 0.86)),
               alpha=nh.IVORY_ALPHA)


def _epicyon():
    """The canid kit (canis_lupus.WOLF) reshaped to Epicyon (2026-12-28): scaled to a 0.91 m withers
    (x1.12), a heavy, deep-chested, broad trunk (chest floor 0.45 of the withers as on the restoration,
    wolf 0.51; 15% longer, 25% wider; withers a little above the croup), thick limbs (x1.35) with short
    metapodials, a thick neck carrying the head at shoulder level, and this script's own lofted
    hyena-like skull (SKULL / JAW, unchanged) with its zygomatic bulge."""
    P = copy.deepcopy(cl.WOLF)
    P["scale"] = 1.12
    P["trunk"] = [(round(y * 1.15, 3), zt + (0.03 if y < -0.1 else 0.0) - (0.03 * (y - 0.1) / 0.5 if y > 0.1 else 0.0),
                   zb - (0.08 if y < 0.0 else 0.05), hw * 1.25, kb * 0.8)
                  for y, zt, zb, hw, kb in P["trunk"]]
    f, h = P["front"], P["hind"]
    f.update(x=0.10, shoulder=(-0.46, 0.56), elbow=(-0.35, 0.37), carpus=(-0.37, 0.12), fet=(-0.385, 0.045),
             paw=(-0.42, 0.0), r=[v * 1.35 for v in f["r"]], paw_r=0.042)
    h.update(x=0.095, hip=(0.40, 0.66), stifle=(0.27, 0.44), hock=(0.48, 0.18), fet=(0.455, 0.045), paw=(0.425, 0.0),
             r=[v * 1.35 for v in h["r"]], paw_r=0.040, thigh=(0.10, 0.19, 0.22))
    P["neck"] = dict(root=(-0.45, 0.64), head=(-0.66, 0.77), r0=(0.19, 0.165), r1=(0.15, 0.135), ruff=0.0)
    P["head_pitch"] = 14
    P["skull"], P["jaw"] = SKULL, JAW
    P["cheek"] = (0.38, 0.29, 0.04, (0.10, 0.18, 0.12))      # zygomatic arch / masseter bulge
    P["brow"] = (0.5, 0.0, 0.15)     # no fur tuft (buried inside the skull)
    P["tail"] = dict(root=(0.54, 0.63), pts=[(0.60, 0.60), (0.645, 0.535), (0.675, 0.462), (0.69, 0.393), (0.693, 0.345)],
                     r=[0.042, 0.050, 0.056, 0.056, 0.046, 0.022])
    P["iris"] = (0.50, 0.33, 0.12)
    return P


SPEC = q.Spec(
    name="EpicyonHaydeniRest" if REST else "EpicyonHaydeni",
    rest=REST,
    leg_f=0.44, leg_h=0.43, length=0.86, girth=(0.185, 0.24), belly=0.95,
    leg_r=(0.064, 0.056), leg_taper=0.55, foot="paw", foot_r=1.1, stride=0.14,
    neck_len=0.25, neck_angle=30, neck_r=(0.19, 0.15),
    head_len=0.37, head_r=(0.08, 0.09), snout_r=(0.035, 0.04), head_pitch=14, cranium=1.0, jaw=0.0,
    eye_t=0.585, eye_u=0.82, eye_r=0.023,
    ears="none", tail_len=0.0,
    coat=(0.64, 0.47, 0.28), dark=(0.40, 0.37, 0.32), pale=(0.86, 0.80, 0.68),
    pattern=q.combine(grey_saddle((0.48, 0.45, 0.40)), cheeks((0.86, 0.81, 0.70)),
                      q.lower_legs((0.36, 0.31, 0.26), z1=0.75, amount=0.85), eye_liner(),
                      mouth()),
    extra=None, extra_details=face_details,
    shag=0.004, voxel=0.013, max_tris=3600,
)

if __name__ == "__main__":
    cl.install(_epicyon())
    q.main(SPEC)
