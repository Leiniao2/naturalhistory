"""
Procedural Archaeomeryx optatus (middle Eocene of Inner Mongolia, ~45-40 Ma), one of the
earliest ruminants, for map colonies.

A mouse-deer-like little forest ruminant (tools/dossiers/animals/archaeomeryx_optatus.md;
AMNH skeleton figured by Matthew & Granger 1925 and Colbert 1941; living Tragulus as the
look-alike): ~40 cm head and body, a rounded, strongly arched back rising to a high rump (hind
legs much longer than the fore), pencil-thin legs with small paired hooves and side toes, a
short neck carrying a small wedge-shaped head low and forward, big dark eyes, a pointed muzzle
with a dark moist nose, medium rounded ears, and a short tail. Hornless. Warm brown agouti coat
with paler underparts and pale throat stripes (inferred from chevrotains).

Everything species-specific is built here and swapped into nh_neo_quad for this process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeomeryx_optatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeomeryxOptatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged


def _rest_drop():
    """(drop_f, drop_h): how much lower nh_neo_quad.rest_spec() puts leg_f/leg_h under REST,
    measured from this script's own (standing) SPEC - not from L.s, which by the time trunk()/
    tail() run is already rest_spec(SPEC) with leg_f/leg_h already reduced (re-lowering that would
    only catch the small remainder rest_spec() leaves above the leg radius). trunk()/tail() below
    are fixed absolute-metre shells, and the Layout subclass's neck0 is a fixed absolute point too
    (none built from the base Layout.zf/zh, since this script swaps its own q.torso/q.tail/Layout
    in for the generic ones), so under Spec.rest they must shift down by this themselves to settle
    with the REST-folded legs."""
    if not SPEC.rest:
        return 0.0, 0.0
    rs = q.rest_spec(SPEC)
    return SPEC.leg_f - rs.leg_f, SPEC.leg_h - rs.leg_h


def _drop_at(s, y, df, dh):
    return df + (dh - df) * nh.smoothstep(-s.length / 2, s.length / 2, y)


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
    s = L.s
    c = q.colour_of(s, q.COAT)
    df, dh = _rest_drop()
    rows = [(y, zt, zb, hw) for y, zt, zb, hw in TRUNK]
    # egg sections from TRUNK (y, z top, z bottom, half width): narrower over the spine
    bm = bmesh.new()
    sides = 26
    rings = []
    for y, zt, zb, hw in [tuple(r) for r in _catmull(rows, 3)]:
        zc, hh = (zt + zb) / 2 - _drop_at(s, y, df, dh), (zt - zb) / 2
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
# sizeCm): withers 0.41, a rounded back arching up to a high rump at 0.50, chest floor 0.23.
TRUNK = [
    (-0.245, 0.350, 0.290, 0.026),
    (-0.228, 0.378, 0.258, 0.056),
    (-0.194, 0.398, 0.238, 0.074),
    (-0.130, 0.412, 0.232, 0.082),
    (-0.045, 0.438, 0.238, 0.086),
    (0.045, 0.468, 0.250, 0.086),
    (0.117, 0.490, 0.266, 0.084),
    (0.180, 0.500, 0.282, 0.082),
    (0.232, 0.494, 0.300, 0.076),
    (0.275, 0.470, 0.325, 0.060),
    (0.302, 0.438, 0.360, 0.034),
    (0.313, 0.405, 0.390, 0.012),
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
COAT = (0.55, 0.40, 0.24)
FACE = (0.44, 0.34, 0.24)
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
    top = Vector((x * 0.40, y0 + 0.005, 0.350))
    elbow = Vector((x * 0.95, y0 + 0.030, 0.225))
    carpus = Vector((x, y0 + stride * 0.55 + 0.004, 0.100))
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
    """A short tail hanging close to the rump."""
    c = q.colour_of(L.s, q.COAT)
    root = Vector((0, 0.300, 0.430))
    b.add(nh.tube([tuple(root), tuple(root + Vector((0, 0.022, -0.022))), tuple(root + Vector((0, 0.030, -0.060)))],
                  [0.013, 0.011, 0.005], sides=10), c)


def tail_rest(b, L):
    """REST: the same short tail, its root lowered with the hindquarters."""
    c = q.colour_of(L.s, q.COAT)
    _df, dh = _rest_drop()
    root = Vector((0, 0.300, 0.430 - dh))
    pts = [root, root + Vector((0, 0.022, -0.022)), root + Vector((0, 0.030, -0.060))]
    floor = 0.004
    pts = [Vector((p.x, p.y, max(p.z, floor))) for p in pts]
    b.add(nh.tube([tuple(p) for p in pts], [0.013, 0.011, 0.005], sides=10), c)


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
        bm, col = _ear(q0 - qn * 0.003, (sx * 0.50, 0.40, 0.90), (sx * 0.45, -1.0, 0.1), 0.052, 0.024, 0.009, 0.003,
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
    stripes; paler belly; darker legs."""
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
    """The builder's layout with this species' neck root and neck direction. neck0 is a fixed
    absolute point (not derived from self.zf, unlike the base class), so under REST it needs its
    own share of _rest_drop()'s front-end drop to settle with the lowered body."""
    def __init__(self, s):
        super().__init__(s)
        df, _dh = _rest_drop()
        self.neck0 = Vector((0, -0.205, 0.360 - df))
        self.neck_dir = Vector((0, -0.90, 0.42)).normalized()
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4


SPEC = q.Spec(
    name="ArchaeomeryxOptatusRest" if REST else "ArchaeomeryxOptatus",
    rest=REST,
    leg_f=0.26, leg_h=0.30, length=0.38, girth=(0.10, 0.12),
    leg_r=(0.022, 0.026),   # matches this script's own custom leg radii (see hesperocyon_gregarius.py)
    stride=0.05,
    neck_len=0.10, neck_r=(0.06, 0.045),
    head_len=0.15, head_r=(0.03, 0.035), snout_r=(0.015, 0.02), head_pitch=22, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.035 / 0.15), eye_r=0.0125, ears="none",
    tail_len=0.0,
    coat=COAT, dark=(0.50, 0.32, 0.17), pale=PALE, leg_col=(0.36, 0.27, 0.19),
    hoof_col=(0.12, 0.10, 0.08), countershade=0.8, shag=0.0025,
    pattern=colours, voxel=0.0070, max_tris=2900,
    extra=extra, extra_details=face_details,
)
q.Layout = Layout
_L = Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)

# species-specific parts (this process only; the shared builder is unchanged)
q.torso = trunk
q.leg_front = leg_front
q.leg_hind = leg_hind
q.neck_head = neck_head
q.tail = tail
q.tail_rest = tail_rest
q.set_eye = set_eye

if __name__ == "__main__":
    q.main(SPEC)
