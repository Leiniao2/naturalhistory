"""
Procedural Hesperocyon gregarius (middle Eocene - early Oligocene of North America, ~42-30 Ma),
the earliest well-known canid, for map colonies.

Built like a civet, not a dog (tools/dossiers/animals/hesperocyon_gregarius.md): a long, low,
supple trunk ~3x as long as the shoulder is high, with the back arched highest over the loins;
short legs (belly ~0.45 of shoulder height above the ground), plantigrade forefeet and
semi-digitigrade hind feet with five clawed toes; a short neck carrying a small, long-snouted
head low and level with the back; a long tail (~0.65 of head and body) hanging back and down
with a lift at the end. Head after the skull (long, low, narrow snout, orbit at mid-skull, flat
forehead with no stop) fleshed out like a grey fox / palm civet: small black nose pad, long
mouth line, lean cheeks, medium side-facing eyes, medium rounded-triangular ears set high and
back. Grizzled grey-brown coat, darker legs and tail tip, faint tail rings, pale throat, cheeks
and lips (restoration; inferred).

Everything species-specific is built here and swapped into nh_neo_quad for this process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hesperocyon_gregarius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HesperocyonGregarius.fbx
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
    are fixed absolute-metre shells (not built from Layout.zf/zh, since this script swaps its own
    q.torso/q.tail in for the generic ones), so under Spec.rest they must shift down by this
    themselves to settle with the REST-folded legs (q.neck_head is untouched here, so it already
    settles on its own via the unmodified Layout)."""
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

# Trunk (y, z top, z bottom, half width): shoulder joint y = -0.16, hip +0.16. Measured on the
# Smithsonian restoration over its skeletal diagram scaled to 0.50 m head and body: withers
# 0.16 m, loins 0.185 m, rump 0.17 m, chest floor 0.08 m, belly 0.09-0.10 m.
TRUNK = [
    (-0.180, 0.150, 0.106, 0.019),
    (-0.164, 0.161, 0.087, 0.036),
    (-0.140, 0.166, 0.071, 0.046),
    (-0.090, 0.170, 0.071, 0.050),
    (-0.036, 0.177, 0.083, 0.049),
    (0.018, 0.188, 0.092, 0.045),
    (0.072, 0.192, 0.104, 0.041),
    (0.117, 0.185, 0.106, 0.042),
    (0.153, 0.171, 0.110, 0.039),
    (0.176, 0.157, 0.120, 0.028),
    (0.189, 0.142, 0.130, 0.010),
]

# Head in head lengths (HL 0.10 m): (t, top, bottom, half width, n, kt, kb). Long low skull,
# braincase and zygomatic arches widest at t 0.30-0.38, orbit at t 0.50, flat forehead running
# into a narrow tapering muzzle, square-ish nose pad at the tip.
SKULL = [
    (-0.06, 0.12, -0.08, 0.12, 2.00, 0.20, 0.20),
    (0.04, 0.21, -0.17, 0.21, 2.00, 0.25, 0.20),
    (0.18, 0.255, -0.21, 0.265, 2.00, 0.30, 0.25),
    (0.33, 0.275, -0.205, 0.32, 2.10, 0.40, 0.30),
    (0.47, 0.235, -0.17, 0.225, 2.20, 0.36, 0.25),
    (0.586, 0.17, -0.14, 0.162, 2.40, 0.30, 0.15),
    (0.706, 0.146, -0.122, 0.138, 2.60, 0.26, 0.05),
    (0.818, 0.122, -0.104, 0.113, 2.70, 0.24, 0.05),
    (0.904, 0.104, -0.09, 0.095, 2.70, 0.22, 0.05),
    (0.956, 0.064, -0.055, 0.065, 2.40, 0.15, 0.00),
]
JAW = [
    (0.18, -0.05, -0.215, 0.2, 2.00, 0.20, 0.40),
    (0.38, -0.08, -0.195, 0.14, 2.10, 0.10, 0.40),
    (0.569, -0.09, -0.16, 0.113, 2.20, 0.05, 0.35),
    (0.741, -0.09, -0.13, 0.086, 2.30, 0.00, 0.30),
    (0.861, -0.085, -0.112, 0.063, 2.20, 0.00, 0.30),
    (0.917, -0.09, -0.1, 0.027, 2.00, 0.00, 0.30),
]
EYE_T, EYE_U = 0.50, 0.12
COAT = (0.43, 0.39, 0.31)
DARK = (0.06, 0.05, 0.045)
LEGS = (0.22, 0.19, 0.16)
PALE = (0.82, 0.77, 0.66)
EAR_IN = (0.80, 0.72, 0.62)


def _paw(b, L, heel, ball, r, front):
    """Paw: a sole from the heel to the toes, four toe pads in an arc and a small inner toe
    higher up, each with a short hooked claw (partly retractile, Wang 1994)."""
    s = L.s
    lc = q.colour_of(s, q.LEG)
    fwd = (ball - heel).normalized()
    side = Vector((1, 0, 0))
    b.add(nh.tube([tuple(heel), tuple(heel.lerp(ball, 0.6)), tuple(ball)], [r * 0.85, r * 0.95, r * 0.9], sides=10,
                  scale_xy=(1.15, 0.7)), lc)
    for a in (-0.55, -0.18, 0.18, 0.55):
        toe = ball + fwd * r * (1.0 - abs(a) * 0.5) + side * (a * r * 1.6) + Vector((0, 0, -r * 0.2))
        b.add(nh.ellipsoid(tuple(toe), (r * 0.42, r * 0.55, r * 0.38)), lc)
        s._claws.append((toe + fwd * r * 0.45 + Vector((0, 0, -r * 0.05)),
                         (fwd + Vector((0, 0, -0.9))).normalized(), r * 0.75))
    inner = heel.lerp(ball, 0.75) + side * (-1 if heel.x > 0 else 1) * (-r * 1.1) + Vector((0, 0, r * 0.3))
    b.add(nh.ellipsoid(tuple(inner), (r * 0.35, r * 0.45, r * 0.35)), lc)


def leg_front(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    y0 = -0.145
    top = Vector((x * 0.40, y0 + 0.005, 0.140))
    elbow = Vector((x * 0.95, y0 + 0.020, 0.080))
    wrist = Vector((x * 1.02, y0 + stride * 0.6 - 0.004, 0.022))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.5) + Vector((-x * 0.2, 0.004, 0))), (0.020, 0.030, 0.042)), c)
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.30)), (0.013, 0.015, 0.030)), c)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(wrist, 0.5)), tuple(wrist)],
                  [0.022, 0.014, 0.0105, 0.0085], sides=12), c)
    # plantigrade forefoot: the whole palm on the ground
    heel = Vector((wrist.x, wrist.y + 0.004, 0.009))
    b.add(nh.tube([tuple(wrist), tuple(heel + Vector((0, -0.004, 0.002)))], [0.0085, 0.0085], sides=10), c)
    _paw(b, L, heel, heel + Vector((0, -0.020, -0.002)), 0.0085, True)


def leg_hind(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    y0 = 0.145
    hip = Vector((x * 0.45, y0 + 0.005, 0.150))
    stifle = Vector((x * 0.95, y0 - 0.032 + stride * 0.15, 0.092))
    hock = Vector((x, y0 + 0.040 + stride * 0.5, 0.030))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((-x * 0.15, 0.010, 0))), (0.025, 0.040, 0.050)), c)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.32) + Vector((0, 0.006, 0))), (0.014, 0.018, 0.030)), c)
    b.add(nh.ellipsoid(tuple(Vector((x * 0.7, stifle.y + 0.014, 0.105))), (0.024, 0.032, 0.022)), c)   # flank fold
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock)],
                  [0.026, 0.015, 0.011, 0.0085], sides=12), c)
    # semi-digitigrade hind foot: the heel just off the ground, the long sole running forward
    heel = Vector((hock.x, hock.y, 0.014))
    b.add(nh.tube([tuple(hock), tuple(heel + Vector((0, -0.008, 0.0)))], [0.0085, 0.0085], sides=10), c)
    _paw(b, L, heel, heel + Vector((0, -0.030, -0.006)), 0.0088, False)


def neck_head(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 - L.neck_dir * 0.03 + Vector((0, 0.01, -0.012))), tuple(n0.lerp(n1, 0.5)), tuple(n1)],
                  [0.037, 0.031, 0.026], sides=16, scale_xy=(0.85, 1.0)), c)
    HL = s.head_len
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), SKULL, sides=28, steps=3), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), JAW, sides=20, steps=3), c)
    for sx in (-1, 1):
        # zygomatic arch and masseter below and behind the eye; a low brow over the orbit
        b.add(nh.ellipsoid(tuple(_hp(L, 0.36, sx * 0.23, -0.05)), (0.10 * HL, 0.17 * HL, 0.11 * HL)), c)
        # upper lip overhanging the lower jaw at the front
        b.add(nh.ellipsoid(tuple(_hp(L, 0.82, sx * 0.06, -0.07)), (0.05 * HL, 0.12 * HL, 0.045 * HL)), c)
    b.add(nh.ellipsoid(tuple(_hp(L, 0.0, 0, 0.02) + L.neck_dir * 0.005), (0.15 * HL, 0.14 * HL, 0.16 * HL)), c)


def tail(b, L):
    """Long tail (0.32 m, ~0.65 of head and body), thick at the root and evenly furred, hanging
    back and down with the end lifted."""
    c = q.colour_of(L.s, q.COAT)
    root = Vector((0, 0.186, 0.150))
    pts, d = [root], Vector((0, 1, -0.15)).normalized()
    for dz in (-0.10, -0.12, -0.06, 0.04, 0.12, 0.18, 0.20):
        d = (d + Vector((0, 0, dz))).normalized()
        pts.append(pts[-1] + d * 0.045)
    rr = [0.017, 0.019, 0.020, 0.020, 0.019, 0.017, 0.014, 0.007]
    b.add(nh.tube([tuple(p) for p in pts], rr, sides=12), c)


def tail_rest(b, L):
    """REST: the same tail, its root lowered with the hindquarters and trailing back along the
    ground (no upward lift at the tip) instead of hanging clear of it."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    _df, dh = _rest_drop()
    root = Vector((0, 0.186, 0.150 - dh))
    pts, d = [root], Vector((0, 1, -0.05)).normalized()
    for dz in (-0.03, -0.02, 0.0, 0.0, 0.0, 0.0, 0.0):
        d = (d + Vector((0, 0, dz))).normalized()
        pts.append(pts[-1] + d * 0.045)
    floor = 0.006
    pts = [Vector((p.x, p.y, max(p.z, floor))) for p in pts]
    rr = [0.017, 0.019, 0.020, 0.020, 0.019, 0.017, 0.014, 0.007]
    b.add(nh.tube([tuple(p) for p in pts], rr, sides=12), c)


def extra(b, L):
    pass


def face_details(mb, L, surf):
    """Black nose pad with nostrils, cupped ears, the gape, whisker pads."""
    s = L.s
    HL, F, U, X = s.head_len, L.F, L.U, Vector((1, 0, 0))
    rot = Matrix((X, F, U)).transposed()
    p, _n = surf.hit(_hp(L, 0.8, 0, 0.01), F)
    pad = p - F * 0.0015
    mb.add(nh.ellipsoid(tuple(pad), (0.0062, 0.0040, 0.0050), subdivisions=3, rotation=rot,
                        deform=lambda v: 1.0 - 0.15 * max(0.0, v.z) ** 2), DARK)
    for sx in (-1, 1):
        o = pad + F * 0.0035 + X * (sx * 0.0032) - U * 0.0005
        mb.add(nh.ellipsoid(tuple(o), (0.0021, 0.0014, 0.0016), subdivisions=2,
                            rotation=Matrix.Rotation(sx * 0.5, 3, F) @ rot), (0.0, 0.0, 0.0))
    for sx in (-1, 1):
        o = _hp(L, 0.17, sx * 0.20, 0.20)
        q0, qn = surf.near(o)
        bm, col = _ear(q0 - qn * 0.002, (sx * 0.45, 0.25, 1.0), (sx * 0.6, -1.0, 0.0), 0.038, 0.017, 0.006, 0.0025,
                       tuple(x * 0.8 for x in COAT), EAR_IN)
        mb.add(bm, col)
        pts = []
        for t in (0.90, 0.84, 0.76, 0.68, 0.60, 0.54):
            pp, nn = surf.near(_hp(L, t, sx * 0.10, _mouth(t)))
            pts.append(pp - nn * 0.0002)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0006, 0.0008, 0.0009, 0.0009, 0.0008, 0.0004], sides=6), DARK)


def _mouth(t):
    """Lip line (u) along the muzzle: straight and low, curving up a little at the corner."""
    return -0.088 + 0.02 * nh.smoothstep(0.62, 0.52, t)


def colours(co, n, c, s):
    """Grizzled grey-brown; pale lips, cheeks and throat; dark eye line and muzzle top; darker legs;
    faint rings and a dark tip on the tail."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if -0.1 < t < 1.2 and abs(u) < 0.4 and abs(d.x) < 0.04:
        pale = nh.smoothstep(0.0, -0.08, u) * nh.smoothstep(0.30, 0.45, t)
        lip = nh.smoothstep(0.03, -0.03, u) * nh.smoothstep(0.60, 0.75, t) * nh.smoothstep(0.05, 0.08, w)
        cheek = max(0.0, 1.0 - math.hypot((t - 0.38) / 0.14, (u + 0.02) / 0.09)) * nh.smoothstep(0.15, 0.22, w)
        c = nh.lerp(c, PALE, min(1.0, 0.9 * pale + 0.85 * lip + 0.8 * cheek))
        if t > 0.55 and u > 0.0:     # darker top of the muzzle
            c = nh.lerp(c, (0.24, 0.20, 0.16), 0.7 * nh.smoothstep(0.55, 0.75, t))
        # dark almond rim round the eye drawn out toward the nose (tear line), as in foxes
        dt = (t - EYE_T) * (0.55 if t > EYE_T else 1.1)
        r = math.hypot(dt, (u - EYE_U + 0.25 * max(0.0, t - EYE_T)) * 1.3)
        c = nh.lerp(c, (0.10, 0.08, 0.07), 0.9 * nh.smoothstep(0.14, 0.11, r) * nh.smoothstep(0.08, 0.12, w))
        if 0.52 < t < 0.93 and w > 0.03:
            k = 1.0 - min(1.0, abs(u - _mouth(t)) / 0.02)
            c = nh.lerp(c, DARK, 0.9 * max(0.0, k))
        return c
    if co.y > 0.195:      # tail: faint rings, dark tip
        k = 0.5 + 0.5 * math.sin((co.y - 0.195) * 70 + co.z * 40)
        c = nh.lerp(c, (0.24, 0.21, 0.17), 0.35 * nh.smoothstep(0.6, 0.9, k))
        if co.y > 0.40 or (co.y > 0.36 and co.z > 0.05):
            c = nh.lerp(c, (0.15, 0.13, 0.11), 0.6)
        return c
    if co.z < 0.11:       # darker legs and feet
        c = nh.lerp(c, LEGS, 0.9 * nh.smoothstep(0.11, 0.075, co.z))
    if co.y < -0.15 and n.z < -0.1 and co.z > 0.07:   # pale throat and chest
        c = nh.lerp(c, PALE, 0.7 * nh.smoothstep(-0.1, -0.5, n.z))
    return c


_set_eye = q.set_eye


def set_eye(mb, at, out, r, skin, forward, iris=None):
    """Dark amber-brown eye, sunk so only the front shows."""
    out = Vector(out).normalized()
    _set_eye(mb, Vector(at) - out * r * 0.15, out, r, skin, forward, iris=(0.20, 0.12, 0.05))


SPEC = q.Spec(
    name="HesperocyonGregariusRest" if REST else "HesperocyonGregarius",
    rest=REST,
    leg_f=0.08, leg_h=0.09, length=0.29, girth=(0.045, 0.045),
    leg_r=(0.018, 0.022),   # matches this script's own custom leg radii (leg_front/leg_hind ignore
                            # Spec.leg_r directly, but rest_spec()'s drop and the generic REST legs'
                            # thickness both read it)
    stride=0.025,
    neck_len=0.065, neck_angle=14, neck_r=(0.04, 0.03),
    head_len=0.100, head_r=(0.02, 0.022), snout_r=(0.01, 0.01), head_pitch=10, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.022 / 0.100), eye_r=0.0095, ears="none",
    tail_len=0.0,
    coat=COAT, dark=(0.30, 0.27, 0.22), pale=PALE, leg_col=LEGS,
    countershade=0.7, shag=0.0012,
    pattern=colours, voxel=0.0034, max_tris=2700,
    extra=extra, extra_details=face_details,
)
_L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)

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
