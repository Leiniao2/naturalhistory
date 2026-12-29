"""
Procedural Diacodexis pakistanensis (early Eocene of Pakistan, ~50 Ma), one of the oldest
even-toed ungulates, for map colonies.

A hare-sized, slender, leaping forest animal (tools/dossiers/animals/diacodexis_pakistanensis.md;
skeleton of D. metsiacus, Rose 1982; restorations of D. antunesi and D. pakistanensis on
Commons): ~50 cm head and body with a tail nearly as long, thin and carried in a low curve; long
slender legs, the hind legs much longer, so the back arches up to a high rump; a short neck; a
small, pointed head with big eyes, medium leaf-shaped ears and a narrow muzzle (soft tissues
after the water chevrotain / mouse-deer). Four-toed feet with small hoof-like nails on digits
III and IV and short side toes. Brown agouti coat, paler belly and throat with faint pale throat
stripes, darker tail rings toward the tip (inferred from chevrotains; restorations vary).

Everything species-specific is built here and swapped into nh_neo_quad for this process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/diacodexis_pakistanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DiacodexisPakistanensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# ---------------------------------------------------------------- lofting helpers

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


def _loft(place, rows, sides=24, steps=3):
    """Closed loft of superelliptic sections. rows: (t, top, bottom, half width, n, kt, kb) with
    kt / kb narrowing the section toward its top / bottom; place(t, x, u) -> world point."""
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
            ring.append(bm.verts.new(Vector(place(t, cc * ww, u))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _ear(base, up, front, H, W, D, T, col_out, col_in):
    """Cupped leaf-shaped ear shell; the hollow faces `front`. Returns (bmesh, colour fn)."""
    up = Vector(up).normalized()
    front = (Vector(front) - up * Vector(front).dot(up)).normalized()
    side = up.cross(front).normalized()
    nu, nv = 9, 8
    bm = bmesh.new()

    def wid(u):
        return W * max(0.0, 1.0 - u ** 2.2) ** 0.55 * (0.75 + 0.5 * u * (1 - u) * 2)

    fr, bk = [], []
    for i in range(nu + 1):
        u = i / nu
        rf, rb = [], []
        for j in range(nv + 1):
            v = -1.0 + 2.0 * j / nv
            cup = D * (1.0 - v * v) * (1.0 - u ** 1.5)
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
    for i in range(nu):
        for j in (0, nv):
            bm.faces.new([fr[i][j], fr[i + 1][j], bk[i + 1][j], bk[i][j]])
    for j in range(nv):
        bm.faces.new([fr[nu][j], fr[nu][j + 1], bk[nu][j + 1], bk[nu][j]])
        bm.faces.new([fr[0][j], bk[0][j], bk[0][j + 1], fr[0][j + 1]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        d = Vector(co) - Vector(base)
        u = max(0.0, d.dot(up) / H)
        v = abs(d.dot(side)) / max(wid(min(u, 0.99)), 1e-4)
        if n.dot(front) > 0.2:
            return nh.lerp(col_out, col_in, nh.smoothstep(0.95, 0.55, v) * nh.smoothstep(0.95, 0.7, u))
        return col_out
    return bm, col


def _hp(L, t, w=0.0, u=0.0):
    """A point in the head frame: t along the head axis (occiput 0, nose 1), w sideways, u up,
    all in head lengths."""
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * (u * HL)


def trunk(b, L):
    c = q.colour_of(L.s, q.COAT)
    rows = [(y, zt, zb, hw) for y, zt, zb, hw in TRUNK]
    # egg sections from TRUNK (y, z top, z bottom, half width): narrower over the spine
    bm = bmesh.new()
    sides = 26
    rings = []
    for y, zt, zb, hw in [tuple(r) for r in _catmull(rows, 3)]:
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - 0.22 * max(0.0, sa) ** 1.6 + 0.03 * max(0.0, -sa))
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



# ---------------------------------------------------------------- measurements (metres)

# Trunk (y, z top, z bottom, half width), modelled at an arbitrary scale (the game rescales by
# sizeCm): withers 0.43, the back arching up to a high rump at 0.51, chest floor 0.25.
TRUNK = [
    (-0.245, 0.370, 0.300, 0.026),
    (-0.228, 0.398, 0.268, 0.052),
    (-0.194, 0.418, 0.250, 0.068),
    (-0.130, 0.428, 0.246, 0.074),
    (-0.045, 0.445, 0.256, 0.075),
    (0.045, 0.470, 0.272, 0.074),
    (0.117, 0.492, 0.290, 0.072),
    (0.180, 0.506, 0.302, 0.072),
    (0.232, 0.505, 0.318, 0.068),
    (0.275, 0.490, 0.342, 0.055),
    (0.302, 0.462, 0.375, 0.032),
    (0.313, 0.432, 0.405, 0.012),
]

# Head (HL 0.18 m) in head lengths: a short, tapering deer head, rounded forehead, big orbits
# at t 0.46 (eye-nose 0.54 HL), tapering muzzle to a moist black nose, pale lips and chin.
SKULL = [
    (-0.05, 0.11, -0.07, 0.10, 2.0, 0.2, 0.2),
    (0.04, 0.215, -0.17, 0.19, 2.0, 0.25, 0.2),
    (0.16, 0.255, -0.22, 0.235, 2.0, 0.30, 0.25),
    (0.30, 0.255, -0.22, 0.245, 2.1, 0.36, 0.30),
    (0.44, 0.215, -0.19, 0.195, 2.2, 0.36, 0.25),
    (0.58, 0.160, -0.15, 0.135, 2.4, 0.28, 0.15),
    (0.72, 0.126, -0.124, 0.100, 2.5, 0.22, 0.08),
    (0.85, 0.104, -0.104, 0.082, 2.5, 0.20, 0.05),
    (0.95, 0.085, -0.085, 0.070, 2.4, 0.20, 0.05),
    (1.02, 0.050, -0.050, 0.048, 2.2, 0.15, 0.0),
]
JAW = [
    (0.12, -0.05, -0.26, 0.18, 2.0, 0.2, 0.40),
    (0.30, -0.09, -0.26, 0.15, 2.0, 0.1, 0.40),
    (0.50, -0.11, -0.20, 0.10, 2.2, 0.05, 0.35),
    (0.70, -0.11, -0.16, 0.075, 2.3, 0.0, 0.30),
    (0.86, -0.10, -0.135, 0.058, 2.3, 0.0, 0.30),
    (0.95, -0.10, -0.120, 0.035, 2.0, 0.0, 0.3),
]
EYE_T, EYE_U = 0.44, 0.10
COAT = (0.50, 0.38, 0.25)
FACE = (0.42, 0.33, 0.24)
DARK = (0.04, 0.035, 0.03)
PALE = (0.88, 0.83, 0.74)
EAR_IN = (0.92, 0.88, 0.82)


def _hooves(b, L, foot, r):
    """Two small pointed hooves and two dewclaws behind them."""
    hc = q.colour_of(L.s, q.HOOFC)
    for sx in (-1, 1):
        tip = foot + Vector((sx * r * 0.40, -r * 1.35, r * 0.10))
        heel = foot + Vector((sx * r * 0.36, r * 0.30, r * 1.05))
        b.add(nh.tube([tuple(heel), tuple(heel.lerp(tip, 0.55)), tuple(tip)], [r * 0.60, r * 0.56, r * 0.18],
                      sides=10, scale_xy=(0.8, 1.0)), hc)
        b.add(nh.ellipsoid(tuple(foot + Vector((sx * r * 0.80, r * 0.70, r * 1.6))), (r * 0.24, r * 0.32, r * 0.26)), hc)


def leg_front(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    y0 = -0.162
    foot = Vector((x, y0 + stride, 0.0))
    top = Vector((x * 0.40, y0 + 0.005, 0.370))
    elbow = Vector((x * 0.95, y0 + 0.030, 0.240))
    carpus = Vector((x, y0 + stride * 0.55 + 0.004, 0.105))
    fet = Vector((x, foot.y + 0.006, 0.022))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.55) + Vector((-x * 0.30, 0.006, 0))), (0.022, 0.040, 0.070)), c)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.28)), (0.019, 0.022, 0.058)), c)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.55)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet)], [0.030, 0.021, 0.013, 0.012, 0.009, 0.010], sides=12), c)
    _hooves(b, L, foot, 0.014)


def leg_hind(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    y0 = 0.180
    foot = Vector((x, y0 + stride * 0.9 + 0.035, 0.0))
    hip = Vector((x * 0.55, y0 + 0.015, 0.455))
    stifle = Vector((x * 0.95, y0 - 0.060 + stride * 0.15, 0.300))
    hock = Vector((x, y0 + 0.095 + stride * 0.55, 0.185))
    fet = Vector((x, foot.y + 0.008, 0.022))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((-x * 0.20, 0.020, 0.0))), (0.042, 0.085, 0.105)), c)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.30) + Vector((0, 0.011, 0))), (0.019, 0.028, 0.058)), c)
    b.add(nh.ellipsoid(tuple(Vector((x * 0.7, stifle.y + 0.028, 0.335))), (0.036, 0.056, 0.042)), c)   # flank fold
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet)], [0.044, 0.024, 0.014, 0.012, 0.009, 0.010], sides=12), c)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.012, 0.007))), (0.009, 0.011, 0.015)), c)
    _hooves(b, L, foot, 0.014)


def neck_head(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    n0, n1 = L.neck0, L.head0
    mid = n0.lerp(n1, 0.5) + Vector((0, 0.004, 0))
    b.add(nh.tube([tuple(n0 - L.neck_dir * 0.06 + Vector((0, 0.015, -0.03))), tuple(n0.lerp(n1, 0.2)), tuple(mid),
                   tuple(n1)], [0.062, 0.050, 0.040, 0.034], sides=16, scale_xy=(0.72, 1.0)), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), SKULL, sides=28, steps=3), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), JAW, sides=20, steps=3), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(_hp(L, 0.24, sx * 0.15, -0.13)), (0.07 * HL, 0.15 * HL, 0.11 * HL)), c)   # masseter
        b.add(nh.ellipsoid(tuple(_hp(L, 0.93, sx * 0.045, -0.07)), (0.05 * HL, 0.08 * HL, 0.055 * HL)), c)  # upper lip
    b.add(nh.ellipsoid(tuple(_hp(L, 0.88, 0, -0.165)), (0.06 * HL, 0.09 * HL, 0.045 * HL)), c)               # chin
    b.add(nh.ellipsoid(tuple(_hp(L, 0.0, 0, 0.03) + L.neck_dir * 0.01), (0.13 * HL, 0.13 * HL, 0.15 * HL)), c)
    b.add(nh.ellipsoid(tuple(_hp(L, 0.06, 0, -0.18)), (0.11 * HL, 0.15 * HL, 0.12 * HL)), c)


def tail(b, L):
    """A long thin tail, nearly as long as head and body, hanging back in a low curve with the
    end swung aside and lifted."""
    c = q.colour_of(L.s, q.COAT)
    root = Vector((0, 0.300, 0.455))
    # relaxed: falls away from the rump, sags through the middle and the end swings off to one
    # side with a slight lift (not a rod held out)
    pts, d = [root], Vector((0, 1, -0.45)).normalized()
    for dz, dx in ((-0.22, 0.0), (-0.20, 0.03), (-0.12, 0.05), (-0.04, 0.07), (0.04, 0.08), (0.10, 0.08), (0.12, 0.07), (0.10, 0.05)):
        d = (d + Vector((dx, 0, dz))).normalized()
        p = pts[-1] + d * 0.052
        p.z = max(p.z, 0.012)
        pts.append(p)
    rr = [0.016, 0.013, 0.011, 0.010, 0.0095, 0.009, 0.008, 0.007, 0.004]
    b.add(nh.tube([tuple(p) for p in pts], rr, sides=10), c)


def extra(b, L):
    pass


def face_details(mb, L, surf):
    """Cupped leaf ears, the dark nose pad and nostrils, the gape."""
    s = L.s
    HL, F, U, X = s.head_len, L.F, L.U, Vector((1, 0, 0))
    rot = Matrix((X, F, U)).transposed()
    p, _n = surf.hit(_hp(L, 0.9, 0, 0.0), F)
    pad = p - F * 0.002
    mb.add(nh.ellipsoid(tuple(pad), (0.0080, 0.0055, 0.0070), subdivisions=3, rotation=rot,
                        deform=lambda v: 1.0 - 0.15 * max(0.0, v.z) ** 2), DARK)
    for sx in (-1, 1):
        o = pad + F * 0.0042 + X * (sx * 0.0045) - U * 0.001
        mb.add(nh.ellipsoid(tuple(o), (0.0026, 0.0018, 0.0023), subdivisions=2,
                            rotation=Matrix.Rotation(sx * 0.5, 3, F) @ rot), (0.0, 0.0, 0.0))
        o = _hp(L, 0.12, sx * 0.16, 0.20)
        q0, qn = surf.near(o)
        bm, col = _ear(q0 - qn * 0.003, (sx * 0.45, 0.35, 0.95), (sx * 0.45, -1.0, 0.1), 0.060, 0.022, 0.008, 0.003,
                       (0.55, 0.42, 0.30), EAR_IN)
        mb.add(bm, col)
        pts = []
        for t in (0.97, 0.90, 0.82, 0.74, 0.66, 0.60):
            pp, nn = surf.near(_hp(L, t, sx * 0.09, _mouth(t)))
            pts.append(pp - nn * 0.0003)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0009, 0.0012, 0.0013, 0.0012, 0.0010, 0.0005], sides=6), DARK)


def _mouth(t):
    return -0.128 - 0.02 * nh.smoothstep(0.80, 0.62, t)


def colours(co, n, c, s):
    """Brown agouti coat; greyer face with pale lips, chin and eye ring; cream throat with pale
    stripes; paler belly; darker legs; darker rings on the tail."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if -0.1 < t < 1.2 and abs(u) < 0.45 and abs(d.x) < 0.06:
        c = nh.lerp(c, FACE, 0.75 * nh.smoothstep(0.1, 0.4, t))
        lips = nh.smoothstep(0.80, 0.90, t) * nh.smoothstep(-0.05, -0.11, u)
        chin = nh.smoothstep(0.30, 0.55, t) * nh.smoothstep(-0.12, -0.18, u)
        ring = max(0.0, 1.0 - math.hypot((t - EYE_T) / 0.13, (u - EYE_U) / 0.09)) * nh.smoothstep(0.10, 0.15, w)
        c = nh.lerp(c, PALE, min(1.0, max(lips, chin) * 0.9 + ring * 0.8))
        # dark line from the front corner of the eye toward the nose (preorbital gland)
        dt = (t - EYE_T) * (0.6 if t > EYE_T else 1.2)
        r = math.hypot(dt, (u - EYE_U + 0.35 * max(0.0, t - EYE_T)) * 1.6)
        c = nh.lerp(c, (0.12, 0.09, 0.07), 0.8 * nh.smoothstep(0.10, 0.075, r) * nh.smoothstep(0.10, 0.15, w))
        band = 0.0
        c = nh.lerp(c, PALE, 0.7 * band)
        if 0.58 < t < 0.98 and w > 0.03:
            k = 1.0 - min(1.0, abs(u - _mouth(t)) / 0.02)
            c = nh.lerp(c, DARK, 0.8 * max(0.0, k))
        return c
    if co.z < 0.22:
        c = nh.lerp(c, (0.42, 0.30, 0.20), 0.7 * nh.smoothstep(0.22, 0.12, co.z))
    if co.y > 0.31:     # tail: darker rings toward the tip
        k = 0.5 + 0.5 * math.sin((co.y - 0.31) * 60.0)
        c = nh.lerp(c, (0.22, 0.17, 0.12), (0.25 + 0.4 * nh.smoothstep(0.4, 0.6, co.y)) * nh.smoothstep(0.55, 0.85, k))
        return c
    if co.y < -0.19 and n.z < -0.1 and co.z > 0.26:   # cream throat with pale stripes
        k = 0.5 + 0.5 * math.sin(co.x * 160.0)
        c = nh.lerp(c, PALE, (0.45 + 0.35 * k) * nh.smoothstep(-0.1, -0.5, n.z))
    return c


_set_eye = q.set_eye


def set_eye(mb, at, out, r, skin, forward, iris=None):
    """Big, dark, slightly bulging eye (a small forest browser active at dusk)."""
    out = Vector(out).normalized()
    _set_eye(mb, Vector(at) - out * r * 0.18, out, r, skin, forward, iris=(0.05, 0.035, 0.025))


class Layout(q.Layout):
    """The builder's layout with this species' neck root and neck direction."""
    def __init__(self, s):
        super().__init__(s)
        self.neck0 = Vector((0, -0.205, 0.385))
        self.neck_dir = Vector((0, -0.80, 0.60)).normalized()
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4


SPEC = q.Spec(
    name="DiacodexisPakistanensis",
    leg_f=0.26, leg_h=0.30, length=0.38, girth=(0.10, 0.12),
    stride=0.05,
    neck_len=0.11, neck_r=(0.06, 0.045),
    head_len=0.15, head_r=(0.03, 0.035), snout_r=(0.015, 0.02), head_pitch=16, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.035 / 0.15), eye_r=0.0125, ears="none",
    tail_len=0.0,
    coat=COAT, dark=(0.50, 0.32, 0.17), pale=PALE, leg_col=(0.36, 0.27, 0.19),
    hoof_col=(0.12, 0.10, 0.08), countershade=0.8, shag=0.0025,
    pattern=colours, voxel=0.0070, max_tris=2900,
    extra=extra, extra_details=face_details,
)
q.Layout = Layout
_L = Layout(SPEC)

# species-specific parts (this process only; the shared builder is unchanged)
q.torso = trunk
q.leg_front = leg_front
q.leg_hind = leg_hind
q.neck_head = neck_head
q.tail = tail
q.set_eye = set_eye

if __name__ == "__main__":
    q.main(SPEC)
