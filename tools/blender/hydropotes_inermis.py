"""
Procedural Hydropotes inermis (Chinese water deer; living, eastern China and Korea) for map
colonies.

A small, hunched, antlerless deer (tools/dossiers/animals/hydropotes_inermis.md): head and body
~0.90 m, ~0.50 m at the withers and ~0.56 m at the rump (the hind legs are longer, so the back
rises to the haunches), a deep trunk, a fairly long thick neck carried up at ~55 deg, a short
tapering head with big dark eyes, a black nose and large, rounded "teddy-bear" ears (~0.5 of
the head) set high and spread; a tiny tail. Bucks carry long, curved, tusk-like upper canines
hanging below the lip (5-8 cm); does have only tiny canines (--female: the doe,
HydropotesInermisFemale.fbx, species.json femaleModel). Coarse reddish-brown summer coat
(greyer in winter), grey-brown face with a pale chin, lips and eye ring, cream throat and belly,
white inside the ears. Measured on Commons photos (male side, Whipsnade front, stuffed head,
RVC skeleton).

Everything species-specific is built here and swapped into nh_neo_quad for this process only.
Faces -Y, pivot on the ground.

--rest: the lying-down pose (HydropotesInermisRest.fbx / ...FemaleRest.fbx, species.json
restModel/femaleRestModel). The trunk and neck root are this script's own absolute-metre values
(TRUNK, Layout's neck0), not read off Spec.leg_f/leg_h, so REST needed its own lowered copy of
both (TRUNK_REST, Layout's dropped neck0), both shifted by one REST_DROP - the same kind of
hand-port as diprotodon_optatum.py/hipparion_mediterraneum.py. The short, thin legs have no
sphinx-fold of their own worth building, so REST falls back to nh_neo_quad's generic
leg_front_rest/leg_hind_rest (as hipparion_mediterraneum.py does for its horse legs), given
Spec.leg_r the walking leg's own thin real radius so the fallback doesn't draw stubby thick legs.
colours()'s "dark lower leg"/"cream throat" world-z thresholds are compensated by REST_DROP so
they keep marking the same features of the body once it is lowered (the cosmetic cost: the
generic fallback leg's own lower segment, now above the old z < 0.22 m cutoff, loses its dark
"sock" tint in this pose). The tiny tail (tail(), walking only) is not carried over to REST - it
is "nearly hidden in the rump hair" anyway (generic tail_rest is a no-op here: Spec.tail_len=0).

Usage:
  blender --background --python tools/blender/hydropotes_inermis.py -- [--female] [--rest]
    [--render out.png]

Output: Assets/Resources/Models/Species/HydropotesInermis.fbx (HydropotesInermisFemale.fbx;
--rest: ...Rest.fbx / ...FemaleRest.fbx)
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
    rows = [(y, zt, zb, hw) for y, zt, zb, hw in (TRUNK_REST if L.s.rest else TRUNK_STAND)]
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

FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

# Trunk (y, z top, z bottom, half width): shoulder joint y = -0.18, hip +0.20. Withers 0.50,
# the back rising to the haunches at 0.56, a deep chest (floor 0.26) and a rounded rump.
TRUNK_STAND = [
    (-0.248, 0.430, 0.326, 0.030),
    (-0.230, 0.468, 0.283, 0.062),
    (-0.194, 0.495, 0.247, 0.086),
    (-0.131, 0.503, 0.240, 0.096),
    (-0.045, 0.512, 0.250, 0.100),
    (0.045, 0.528, 0.264, 0.099),
    (0.117, 0.552, 0.280, 0.096),
    (0.180, 0.572, 0.287, 0.097),
    (0.232, 0.570, 0.306, 0.092),
    (0.275, 0.548, 0.321, 0.074),
    (0.302, 0.500, 0.363, 0.040),
    (0.313, 0.465, 0.401, 0.014),
]
# REST: lowers the chest floor (TRUNK_STAND's 0.240 m low point) to ~0.03 m, close to the ground -
# close to rest_spec()'s own default front-leg drop once Spec.leg_r below is given the walking
# leg's real (thin) radius.
REST_DROP = 0.21
TRUNK_REST = [(y, zt - REST_DROP, zb - REST_DROP, hw) for y, zt, zb, hw in TRUNK_STAND]

# Head (HL 0.18 m) in head lengths: a short, tapering deer head, rounded forehead, big orbits
# at t 0.46 (eye-nose 0.54 HL), tapering muzzle to a moist black nose, pale lips and chin.
SKULL = [
    (-0.050, 0.110, -0.070, 0.100, 2.000, 0.200, 0.200),
    (0.040, 0.215, -0.180, 0.190, 2.000, 0.250, 0.200),
    (0.160, 0.265, -0.240, 0.235, 2.000, 0.300, 0.250),
    (0.300, 0.270, -0.250, 0.277, 2.100, 0.360, 0.300),
    (0.440, 0.235, -0.220, 0.232, 2.200, 0.360, 0.250),
    (0.561, 0.194, -0.187, 0.183, 2.400, 0.280, 0.150),
    (0.678, 0.162, -0.161, 0.129, 2.500, 0.220, 0.080),
    (0.788, 0.140, -0.146, 0.112, 2.500, 0.200, 0.050),
    (0.872, 0.119, -0.125, 0.103, 2.400, 0.200, 0.050),
    (0.930, 0.076, -0.078, 0.076, 2.200, 0.150, 0.000),
]
JAW = [
    (0.120, -0.050, -0.290, 0.190, 2.000, 0.200, 0.400),
    (0.300, -0.100, -0.300, 0.160, 2.000, 0.100, 0.400),
    (0.494, -0.130, -0.240, 0.123, 2.200, 0.050, 0.350),
    (0.662, -0.140, -0.200, 0.095, 2.300, 0.000, 0.300),
    (0.796, -0.135, -0.185, 0.081, 2.300, 0.000, 0.300),
    (0.872, -0.130, -0.170, 0.050, 2.000, 0.000, 0.300),
]
EYE_T, EYE_U = 0.46, 0.105
COAT = (0.62, 0.40, 0.22)
FACE = (0.48, 0.40, 0.32)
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
    top = Vector((x * 0.40, y0 + 0.005, 0.430))
    elbow = Vector((x * 0.95, y0 + 0.030, 0.275))
    carpus = Vector((x, y0 + stride * 0.55 + 0.004, 0.120))
    fet = Vector((x, foot.y + 0.006, 0.022))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.55) + Vector((-x * 0.30, 0.006, 0))), (0.028, 0.048, 0.080)), c)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.28)), (0.025, 0.029, 0.066)), c)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.55)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet)], [0.038, 0.028, 0.017, 0.016, 0.0115, 0.0135], sides=12), c)
    _hooves(b, L, foot, 0.018)


def leg_hind(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    y0 = 0.180
    foot = Vector((x, y0 + stride * 0.9 + 0.035, 0.0))
    hip = Vector((x * 0.55, y0 + 0.015, 0.500))
    stifle = Vector((x * 0.95, y0 - 0.055 + stride * 0.15, 0.320))
    hock = Vector((x, y0 + 0.085 + stride * 0.55, 0.175))
    fet = Vector((x, foot.y + 0.008, 0.022))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((-x * 0.20, 0.020, 0.0))), (0.052, 0.095, 0.115)), c)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.30) + Vector((0, 0.011, 0))), (0.023, 0.034, 0.062)), c)
    b.add(nh.ellipsoid(tuple(Vector((x * 0.7, stifle.y + 0.028, 0.355))), (0.046, 0.066, 0.050)), c)   # flank fold
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet)], [0.054, 0.030, 0.018, 0.016, 0.0115, 0.0135], sides=12), c)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.012, 0.007))), (0.011, 0.013, 0.018)), c)
    _hooves(b, L, foot, 0.018)


def neck_head(b, L):
    global _L
    _L = L   # REST: colours() below reads the *current* build's Layout, not a stale module-load one
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    n0, n1 = L.neck0, L.head0
    mid = n0.lerp(n1, 0.5) + Vector((0, 0.004, 0))
    b.add(nh.tube([tuple(n0 - L.neck_dir * 0.06 + Vector((0, 0.015, -0.03))), tuple(n0.lerp(n1, 0.2)), tuple(mid),
                   tuple(n1)], [0.085, 0.068, 0.052, 0.044], sides=16, scale_xy=(0.72, 1.0)), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), SKULL, sides=28, steps=3), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), JAW, sides=20, steps=3), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(_hp(L, 0.24, sx * 0.15, -0.13)), (0.07 * HL, 0.15 * HL, 0.11 * HL)), c)   # masseter
        b.add(nh.ellipsoid(tuple(_hp(L, 0.93, sx * 0.045, -0.07)), (0.05 * HL, 0.08 * HL, 0.055 * HL)), c)  # upper lip
    b.add(nh.ellipsoid(tuple(_hp(L, 0.88, 0, -0.165)), (0.06 * HL, 0.09 * HL, 0.045 * HL)), c)               # chin
    b.add(nh.ellipsoid(tuple(_hp(L, 0.0, 0, 0.03) + L.neck_dir * 0.01), (0.13 * HL, 0.13 * HL, 0.15 * HL)), c)
    b.add(nh.ellipsoid(tuple(_hp(L, 0.06, 0, -0.18)), (0.11 * HL, 0.15 * HL, 0.12 * HL)), c)


def tail(b, L):
    """A tiny tail, nearly hidden in the rump hair."""
    c = q.colour_of(L.s, q.COAT)
    root = Vector((0, 0.300, 0.515))
    b.add(nh.tube([tuple(root), tuple(root + Vector((0, 0.022, -0.020))), tuple(root + Vector((0, 0.030, -0.050)))],
                  [0.016, 0.014, 0.006], sides=10), c)


def extra(b, L):
    pass


def face_details(mb, L, surf):
    """Big cupped round ears, the black nose pad and nostrils, the gape, the buck's tusks."""
    s = L.s
    HL, F, U, X = s.head_len, L.F, L.U, Vector((1, 0, 0))
    rot = Matrix((X, F, U)).transposed()
    p, _n = surf.hit(_hp(L, 0.8, 0, 0.0), F)
    pad = p - F * 0.002
    mb.add(nh.ellipsoid(tuple(pad), (0.0095, 0.0065, 0.0085), subdivisions=3, rotation=rot,
                        deform=lambda v: 1.0 - 0.15 * max(0.0, v.z) ** 2), DARK)
    for sx in (-1, 1):
        o = pad + F * 0.005 + X * (sx * 0.0055) - U * 0.001
        mb.add(nh.ellipsoid(tuple(o), (0.0032, 0.0022, 0.0028), subdivisions=2,
                            rotation=Matrix.Rotation(sx * 0.5, 3, F) @ rot), (0.0, 0.0, 0.0))
        o = _hp(L, 0.13, sx * 0.17, 0.22)
        q0, qn = surf.near(o)
        bm, col = _ear(q0 - qn * 0.003, (sx * 0.50, 0.25, 0.95), (sx * 0.40, -1.0, 0.1), 0.088, 0.030, 0.012, 0.004,
                       (0.55, 0.42, 0.30), EAR_IN)
        mb.add(bm, col)
        pts = []
        for t in (0.86, 0.81, 0.75, 0.69, 0.63, 0.58):
            pp, nn = surf.near(_hp(L, t, sx * 0.09, _mouth(t)))
            pts.append(pp - nn * 0.0003)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0009, 0.0012, 0.0013, 0.0012, 0.0010, 0.0005], sides=6), DARK)
        if not FEMALE:
            # the buck's tusk: an upper canine curving down and back out of the lip, 0.06 m showing
            root = Vector(_hp(L, 0.66, sx * 0.062, -0.11))
            mb.add(q.bent_tube(root, (sx * 0.10, 0.20, -1.0), 0.068, 0.0055, (0, 0.55, 0.15), tip_r=0.0012,
                               flat=0.7), nh.horn_gradient(root, root + Vector((0, 0.02, -0.06)), (0.86, 0.82, 0.72),
                                                           (0.97, 0.95, 0.90)), alpha=nh.IVORY_ALPHA)


def _mouth(t):
    return -0.128 - 0.02 * nh.smoothstep(0.80, 0.62, t)


def colours(co, n, c, s):
    """Reddish-brown coat; grey-brown face with pale lips, chin and eye ring; dark crown;
    cream throat and belly; darker lower legs."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if -0.1 < t < 1.2 and abs(u) < 0.45 and abs(d.x) < 0.06:
        c = nh.lerp(c, FACE, 0.75 * nh.smoothstep(0.1, 0.4, t))
        lips = nh.smoothstep(0.68, 0.78, t) * nh.smoothstep(-0.05, -0.11, u)
        chin = nh.smoothstep(0.30, 0.55, t) * nh.smoothstep(-0.12, -0.18, u)
        ring = max(0.0, 1.0 - math.hypot((t - EYE_T) / 0.13, (u - EYE_U) / 0.09)) * nh.smoothstep(0.10, 0.15, w)
        c = nh.lerp(c, PALE, min(1.0, max(lips, chin) * 0.9 + ring * 0.8))
        # dark line from the front corner of the eye toward the nose (preorbital gland)
        dt = (t - EYE_T) * (0.6 if t > EYE_T else 1.2)
        r = math.hypot(dt, (u - EYE_U + 0.35 * max(0.0, t - EYE_T)) * 1.6)
        c = nh.lerp(c, (0.12, 0.09, 0.07), 0.8 * nh.smoothstep(0.10, 0.075, r) * nh.smoothstep(0.10, 0.15, w))
        band = nh.smoothstep(0.62, 0.70, t) * nh.smoothstep(0.80, 0.74, t) * nh.smoothstep(0.03, -0.03, u)   # pale lips
        c = nh.lerp(c, PALE, 0.7 * band)
        if 0.56 < t < 0.88 and w > 0.03:
            k = 1.0 - min(1.0, abs(u - _mouth(t)) / 0.02)
            c = nh.lerp(c, DARK, 0.8 * max(0.0, k))
        return c
    # the two world-z thresholds below were measured standing; evaluate them against the
    # standing-equivalent height so REST's lowered trunk doesn't read as "lower leg"
    z = co.z + REST_DROP if s.rest else co.z
    if z < 0.22:
        c = nh.lerp(c, (0.42, 0.30, 0.20), 0.7 * nh.smoothstep(0.22, 0.12, z))
    if co.y < -0.20 and n.z < -0.1 and z > 0.30:   # cream throat
        c = nh.lerp(c, PALE, 0.7 * nh.smoothstep(-0.1, -0.5, n.z))
    return c


_set_eye = q.set_eye


def set_eye(mb, at, out, r, skin, forward, iris=None):
    """Big, dark, slightly bulging eye."""
    out = Vector(out).normalized()
    _set_eye(mb, Vector(at) - out * r * 0.18, out, r, skin, forward, iris=(0.05, 0.035, 0.025))


class Layout(q.Layout):
    """The builder's layout with this species' neck root and neck direction."""
    def __init__(self, s):
        super().__init__(s)
        drop = REST_DROP if s.rest else 0.0
        self.neck0 = Vector((0, -0.215, 0.455 - drop))
        self.neck_dir = Vector((0, -0.58, 0.81)).normalized()
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4


SPEC = q.Spec(
    name=("HydropotesInermisFemale" if FEMALE else "HydropotesInermis") + ("Rest" if REST else ""),
    rest=REST,
    leg_f=0.26, leg_h=0.30, length=0.38, girth=(0.10, 0.12),
    leg_r=(0.04, 0.05),   # the walking leg's own real (thin) radius; leg_front/leg_hind ignore
    #                       Spec.leg_r, this is read only by the generic REST fallback legs and
    #                       rest_spec()'s drop
    stride=0.05,
    neck_len=0.17, neck_r=(0.06, 0.045),
    head_len=0.18, head_r=(0.03, 0.04), snout_r=(0.015, 0.02), head_pitch=24, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.04 / 0.18), eye_r=0.0135, ears="none",
    tail_len=0.0,
    coat=COAT, dark=(0.50, 0.32, 0.17), pale=PALE, leg_col=(0.42, 0.30, 0.20),
    hoof_col=(0.12, 0.10, 0.08), countershade=0.8, shag=0.0025,
    pattern=colours, voxel=0.0080, max_tris=2900,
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
