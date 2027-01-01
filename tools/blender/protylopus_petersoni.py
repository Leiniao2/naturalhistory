"""
Procedural Protylopus petersoni (middle-late Eocene of North America, ~46-40 Ma), the oldest and
smallest known camelid, for map colonies.

A slender, hare-legged little browser ~80 cm head and body, ~45 cm at the rump, 15-26 kg
(tools/dossiers/animals/protylopus_petersoni.md): rump higher than the withers (hind legs
longer than the fore), a lightly built deep-chested trunk with a tucked flank, a fairly long
neck held up at ~40 degrees, a small long-muzzled head with big eyes set high and well back,
medium leaf-shaped ears, a short bushy tail, and four-toed feet carrying true hooves (digits III
and IV bear the weight, II and V are small dewclaws). Tawny coat, paler throat and belly,
greyer lower legs and a pale lip and chin (inferred from living camelids and the R. Uchytel
restoration).

Everything species-specific is built here (lofted trunk, legs, neck, head, ears, hooves) and
swapped into nh_neo_quad for this process only; the builder still fuses, paints and adds the eyes.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/protylopus_petersoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtylopusPetersoni.fbx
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


# ---------------------------------------------------------------- measurements (metres)

# Trunk stations (y, z top, z bottom, half width), shoulder joint at y = -0.20, hip at +0.20.
# From the Uchytel restoration scaled to 0.80 m head and body: withers 0.42 m, rump 0.46 m,
# chest floor 0.24 m behind the elbows, flank tucked up to 0.29 m before the stifle.
TRUNK = [
    (-0.300, 0.375, 0.300, 0.030),
    (-0.275, 0.410, 0.262, 0.052),
    (-0.235, 0.425, 0.240, 0.066),
    (-0.170, 0.428, 0.236, 0.074),
    (-0.090, 0.425, 0.243, 0.077),
    (0.000, 0.428, 0.262, 0.076),
    (0.090, 0.438, 0.285, 0.070),
    (0.165, 0.452, 0.300, 0.068),
    (0.225, 0.458, 0.312, 0.068),
    (0.270, 0.450, 0.318, 0.062),
    (0.300, 0.430, 0.330, 0.048),
    (0.318, 0.400, 0.352, 0.022),
]

# Head, in head-length units on the builder's head axis (t from the occiput to the nose, u up).
# A small camelid / early-tylopod skull (Protylopus and Poebrotherium skulls; guanaco and vicuna
# faces for the soft parts): long, narrow, straight-topped muzzle (eye to nose 0.62 of the head),
# large orbits set high just behind mid-head under a bony rim, deep jaw angle and masseter,
# a slight rise over the nasals, a soft rounded nose with slit nostrils and a split upper lip
# overhanging a narrower drooping lower lip.
SKULL = [
    (-0.05, 0.10, -0.06, 0.08, 2.0, 0.2, 0.2),
    (0.02, 0.19, -0.17, 0.15, 2.0, 0.25, 0.2),
    (0.12, 0.225, -0.27, 0.185, 2.0, 0.30, 0.25),
    (0.24, 0.235, -0.31, 0.200, 2.1, 0.34, 0.30),
    (0.36, 0.215, -0.29, 0.170, 2.2, 0.36, 0.30),
    (0.47, 0.170, -0.24, 0.118, 2.4, 0.28, 0.20),
    (0.60, 0.140, -0.205, 0.096, 2.6, 0.20, 0.10),
    (0.74, 0.126, -0.188, 0.090, 2.6, 0.18, 0.05),
    (0.86, 0.122, -0.182, 0.094, 2.5, 0.20, 0.05),
    (0.95, 0.115, -0.170, 0.088, 2.4, 0.26, 0.05),
    (1.01, 0.092, -0.135, 0.076, 2.3, 0.26, 0.05),
    (1.045, 0.045, -0.070, 0.052, 2.1, 0.15, 0.0),
]
JAW = [
    (0.10, -0.05, -0.30, 0.16, 2.0, 0.2, 0.40),
    (0.26, -0.10, -0.33, 0.13, 2.0, 0.1, 0.40),
    (0.44, -0.13, -0.27, 0.090, 2.2, 0.05, 0.35),
    (0.64, -0.15, -0.23, 0.070, 2.3, 0.0, 0.30),
    (0.82, -0.15, -0.225, 0.064, 2.3, 0.0, 0.30),
    (0.92, -0.14, -0.215, 0.056, 2.2, 0.0, 0.30),
    (0.97, -0.145, -0.190, 0.030, 2.0, 0.0, 0.3),
]
EYE_T, EYE_U = 0.40, 0.065
COAT = (0.66, 0.44, 0.24)
EAR_IN = (0.84, 0.74, 0.62)
DARK = (0.08, 0.06, 0.05)


def _hp(L, t, w=0.0, u=0.0):
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * (u * HL)


def trunk(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    df, dh = _rest_drop()
    rows = [(y, zt, zb, hw) for y, zt, zb, hw in TRUNK]
    # egg sections: the rib cage narrower over the spine, fullest below the middle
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


def _hooves(b, L, foot, r, fwd):
    """Two weight-bearing hooves (digits III and IV) and two small dewclaw hooves behind and
    above them (II and V): Protylopus still had four toes, with true hooves rather than pads."""
    s = L.s
    hc = q.colour_of(s, q.HOOFC)
    for sx in (-1, 1):
        tip = foot + Vector((sx * r * 0.40, -r * 1.30 * fwd, r * 0.10))
        heel = foot + Vector((sx * r * 0.36, r * 0.30, r * 1.05))
        b.add(nh.tube([tuple(heel), tuple(heel.lerp(tip, 0.55)), tuple(tip)], [r * 0.60, r * 0.56, r * 0.20],
                      sides=10, scale_xy=(0.8, 1.0)), hc)
        dew = foot + Vector((sx * r * 0.80, r * 0.70, r * 1.55))
        b.add(nh.ellipsoid(tuple(dew), (r * 0.26, r * 0.36, r * 0.28)), hc)


def leg_front(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    lc = q.colour_of(L.s, q.LEG)
    y0 = -0.200
    foot = Vector((x, y0 + stride, 0.0))
    top = Vector((x * 0.40, y0 + 0.005, 0.360))
    elbow = Vector((x * 0.95, y0 + 0.030, 0.245))
    carpus = Vector((x, y0 + stride * 0.55 + 0.004, 0.105))
    fet = Vector((x, foot.y + 0.006, 0.020))
    # scapula / triceps mass blending into the chest, forearm muscle tapering to a slim knee
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.55) + Vector((-x * 0.30, 0.006, 0))), (0.022, 0.040, 0.070)), c)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.28)), (0.022, 0.026, 0.060)), c)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.55)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet)], [0.032, 0.024, 0.015, 0.0145, 0.0105, 0.0125], sides=12), c)
    _hooves(b, L, foot, 0.016, 1.0)


def leg_hind(b, L, x, stride):
    c = q.colour_of(L.s, q.COAT)
    y0 = 0.200
    foot = Vector((x, y0 + stride * 0.9 + 0.035, 0.0))
    hip = Vector((x * 0.55, y0 + 0.015, 0.415))
    stifle = Vector((x * 0.95, y0 - 0.050 + stride * 0.15, 0.275))
    hock = Vector((x, y0 + 0.075 + stride * 0.55, 0.150))
    fet = Vector((x, foot.y + 0.008, 0.020))
    # long flat thigh from the rump to the stifle at flank level, slim gaskin, a clear hock point
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((-x * 0.20, 0.018, 0.0))), (0.044, 0.082, 0.098)), c)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.30) + Vector((0, 0.010, 0))), (0.020, 0.030, 0.055)), c)
    # flank fold: skin from the belly to the stifle, so the thigh is enclosed in the body outline
    b.add(nh.ellipsoid(tuple(Vector((x * 0.7, stifle.y + 0.025, 0.315))), (0.040, 0.060, 0.045)), c)
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet)], [0.046, 0.026, 0.016, 0.0145, 0.0105, 0.0125], sides=12), c)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.011, 0.006))), (0.010, 0.012, 0.016)), c)   # point of the hock
    _hooves(b, L, foot, 0.016, 1.0)


def neck_head(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    # slender neck, deeper at the root and along the throat, blending into the chest
    mid = n0.lerp(n1, 0.5) + Vector((0, 0, 0.006))
    b.add(nh.tube([tuple(n0 - L.neck_dir * 0.05 + Vector((0, 0.01, -0.03))), tuple(n0.lerp(n1, 0.2)), tuple(mid),
                   tuple(n1)], [0.072, 0.058, 0.044, 0.036], sides=16, scale_xy=(0.70, 1.0)), c)
    b.add(nh.ellipsoid(tuple(n0 + L.neck_dir * 0.03 + Vector((0, 0.0, -0.04))), (0.050, 0.060, 0.070)), c)  # neck root
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), SKULL, sides=28, steps=3), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), JAW, sides=20, steps=3), c)
    for sx in (-1, 1):
        # bony orbit rim over a bulging eye, the masseter over the deep jaw angle
        b.add(nh.ellipsoid(tuple(_hp(L, EYE_T - 0.01, sx * 0.090, EYE_U + 0.060)), (0.055 * s.head_len, 0.12 * s.head_len,
                                                                                    0.040 * s.head_len)), c)
        b.add(nh.ellipsoid(tuple(_hp(L, 0.22, sx * 0.12, -0.15)), (0.055 * s.head_len, 0.14 * s.head_len,
                                                                  0.11 * s.head_len)), c)
        # split upper lip lobes and nostril wings
        b.add(nh.ellipsoid(tuple(_hp(L, 0.985, sx * 0.036, -0.075)), (0.046 * s.head_len, 0.06 * s.head_len,
                                                                     0.060 * s.head_len)), c)
        b.add(nh.ellipsoid(tuple(_hp(L, 0.955, sx * 0.052, 0.035)), (0.035 * s.head_len, 0.06 * s.head_len,
                                                                     0.035 * s.head_len)), c)
    # lower lip and chin: a rounded pad hanging just behind the upper lip
    b.add(nh.ellipsoid(tuple(_hp(L, 0.92, 0, -0.175)), (0.060 * s.head_len, 0.09 * s.head_len, 0.050 * s.head_len)), c)
    # poll and throat latch blend the head into the neck
    b.add(nh.ellipsoid(tuple(_hp(L, 0.0, 0, 0.03) + L.neck_dir * 0.01), (0.11 * s.head_len, 0.12 * s.head_len,
                                                                         0.13 * s.head_len)), c)
    b.add(nh.ellipsoid(tuple(_hp(L, 0.05, 0, -0.18) + L.neck_dir * 0.005), (0.10 * s.head_len, 0.15 * s.head_len,
                                                                            0.12 * s.head_len)), c)


def tail(b, L):
    """Short, bushy tail held a little out from the rump, hair flaring toward the tip."""
    c = q.colour_of(L.s, q.COAT)
    root = Vector((0, 0.300, 0.425))
    pts = [root, root + Vector((0, 0.022, 0.004)), root + Vector((0, 0.045, -0.004)), root + Vector((0, 0.064, -0.020)),
           root + Vector((0, 0.076, -0.040))]
    b.add(nh.tube([tuple(p) for p in pts], [0.016, 0.018, 0.022, 0.020, 0.005], sides=12, scale_xy=(1.0, 0.8)), c)


def tail_rest(b, L):
    """REST: the same short bushy tail, its root lowered with the hindquarters."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    _df, dh = _rest_drop()
    root = Vector((0, 0.300, 0.425 - dh))
    pts = [root, root + Vector((0, 0.022, 0.004)), root + Vector((0, 0.045, -0.004)), root + Vector((0, 0.064, -0.020)),
           root + Vector((0, 0.076, -0.040))]
    floor = 0.006
    pts = [Vector((p.x, p.y, max(p.z, floor))) for p in pts]
    b.add(nh.tube([tuple(p) for p in pts], [0.016, 0.018, 0.022, 0.020, 0.005], sides=12, scale_xy=(1.0, 0.8)), c)


def extra(b, L):
    pass


def face_details(mb, L, surf):
    """Cupped leaf ears, slit nostrils, the gape and the cleft of the upper lip."""
    s = L.s
    HL, F, U, X = s.head_len, L.F, L.U, Vector((1, 0, 0))
    for sx in (-1, 1):
        o = _hp(L, 0.10, sx * 0.13, 0.18)
        p, n = surf.near(o)
        base = p - n * 0.004
        bm, col = _ear(base, (sx * 0.45, 0.30, 1.0), (sx * 0.55, -1.0, 0.0), 0.066, 0.015, 0.007, 0.003,
                       tuple(x * 0.85 for x in COAT), EAR_IN)
        mb.add(bm, col)
    for sx in (-1, 1):
        # nostril: a dark comma slit sunk into the front of the nose, slanting up and in
        p, n = surf.hit(_hp(L, 0.9, sx * 0.04, 0.02), tuple(F + X * sx * 0.5))
        up = (U - n * U.dot(n)).normalized()
        side = up.cross(n).normalized()
        rot = Matrix((side, up, n)).transposed() @ Matrix.Rotation(-sx * 0.55, 3, 'Z')
        mb.add(nh.ellipsoid(tuple(p - n * 0.0012), (0.0026, 0.0068, 0.0016), subdivisions=2, rotation=rot), DARK)
        # the gape: a thin dark crease laid on the skin from the lip cleft back to the mouth corner
        pts = []
        for t in (1.0, 0.95, 0.89, 0.83, 0.77, 0.72):
            p, n = surf.near(_hp(L, t, sx * 0.10, _mouth(t)))
            pts.append(p - n * 0.0003)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0008, 0.0011, 0.0012, 0.0012, 0.0010, 0.0005], sides=6), DARK)


def _mouth(t):
    """Height (u) of the lip line along the muzzle: the gape runs back and slightly down from the
    cleft to the corner of the mouth under the front of the cheek."""
    return -0.118 - 0.03 * nh.smoothstep(1.0, 0.70, t)


def colours(co, n, c, s):
    """Grey-brown face with a pale lip, chin and eye ring; cream throat and belly; greyer legs."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if -0.1 < t < 1.2 and abs(u) < 0.45 and abs(d.x) < 0.06:
        k = nh.smoothstep(0.30, 0.65, t)
        c = nh.lerp(c, (0.42, 0.35, 0.29), 0.65 * k)
        lips = nh.smoothstep(0.84, 0.96, t) * nh.smoothstep(-0.03, -0.09, u)
        chin = nh.smoothstep(0.40, 0.70, t) * nh.smoothstep(-0.14, -0.20, u)
        ring = max(0.0, 1.0 - math.hypot((t - EYE_T) / 0.10, (u - EYE_U) / 0.075)) * nh.smoothstep(0.09, 0.12, w)
        c = nh.lerp(c, (0.90, 0.85, 0.76), min(1.0, max(lips, chin) * 0.85 + ring * 0.7))
        if 0.70 < t < 1.06 and w > 0.02:
            k = 1.0 - min(1.0, abs(u - _mouth(t)) / 0.03)
            c = nh.lerp(c, DARK, 0.95 * max(0.0, k) * nh.smoothstep(0.68, 0.74, t))
        if t > 1.0 and w < 0.012 and -0.12 < u < -0.04:   # cleft of the upper lip
            c = nh.lerp(c, DARK, 0.7)
        return c
    if co.z < 0.20:   # greyer lower legs
        c = nh.lerp(c, (0.46, 0.40, 0.34), 0.7 * nh.smoothstep(0.20, 0.10, co.z))
    if co.y < -0.20 and n.z < -0.1 and co.z > 0.26:   # pale throat and fore-chest
        c = nh.lerp(c, (0.88, 0.82, 0.70), 0.75 * nh.smoothstep(-0.1, -0.5, n.z))
    return c


_set_eye = q.set_eye


def set_eye(mb, at, out, r, skin, forward, iris=None):
    """Camelid eye: large and nearly black-brown, sunk so only a low dome shows."""
    out = Vector(out).normalized()
    _set_eye(mb, Vector(at) - out * r * 0.20, out, r, skin, forward, iris=(0.07, 0.045, 0.03))


SPEC = q.Spec(
    name="ProtylopusPetersoniRest" if REST else "ProtylopusPetersoni",
    rest=REST,
    leg_f=0.24, leg_h=0.29, length=0.40, girth=(0.075, 0.095),
    leg_r=(0.028, 0.032),   # matches this script's own custom leg radii (see hesperocyon_gregarius.py)
    stride=0.045,
    neck_len=0.20, neck_angle=48, neck_r=(0.05, 0.035),
    head_len=0.165, head_r=(0.03, 0.036), snout_r=(0.015, 0.02), head_pitch=14, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.036 / 0.165), eye_r=0.017, ears="none",
    tail_len=0.0,
    coat=COAT, dark=(0.50, 0.32, 0.17), pale=(0.90, 0.84, 0.72), leg_col=(0.46, 0.40, 0.34),
    hoof_col=(0.14, 0.11, 0.09), countershade=0.85, shag=0.0015,
    pattern=colours, voxel=0.0075, max_tris=3150,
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
