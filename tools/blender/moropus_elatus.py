"""
Procedural Moropus elatus (early Miocene of North America, ~20-15 Ma), a large schizotheriine
chalicothere, for map colonies.

A horse-headed, claw-footed browser (tools/dossiers/animals/moropus_elatus.md), proportions from
the NPS Agate Fossil Beds life drawing and the AMNH / NMNH / Carnegie mounts: long front legs and
short hind legs, so the back slopes from high withers (~1.85 m) down to a low rump (~0.72 of the
withers); a deep barrel trunk ~1.3x as long as the withers are high; a short thick neck carrying
a long, deep, horse-like head low and forward; three huge compressed claws on each forefoot,
walked on the toe pads with the claws hyperextended clear of the ground; short broad hind feet with
small claws; a short tail. Face after the skull and the Moropus head restoration: small eyes
set well back under a bony rim, deep jaw angle and masseter, long rounded muzzle with a mobile
upper lip and side nostrils, medium pointed ears. Dark brown coat with a reddish neck, a pale
stripe from the eye to the nose and a pale lower face, paler belly (restorations; inferred).

Everything species-specific is built here and swapped into nh_neo_quad for this process only.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/moropus_elatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MoropusElatus.fbx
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
            w = hw * (1.0 - 0.12 * max(0.0, sa) ** 1.6 + 0.03 * max(0.0, -sa))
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

# Body frame: shoulder joint at y = shoulder_y, hip joint at hip_y; withers and rump heights;
# measured on the NPS Moropus elatus drawing scaled to 1.85 m at the withers.
P = dict(shoulder_y=-0.80, hip_y=0.78, withers=1.85, rump=1.34, elbow=0.50, leg_r=0.125, girth=0.44,
         neck_r=(0.27, 0.17), tail=0.36, ear=0.17, neck0=(0, -0.98, 1.50), neck_dir=(0, -0.88, -0.22))

# Trunk (y, z top, z bottom, half width): high withers, back sloping to a low rump, deep barrel.
TRUNK = [
    (-1.12, 1.46, 1.14, 0.10),
    (-1.04, 1.63, 1.02, 0.25),
    (-0.93, 1.77, 0.95, 0.35),
    (-0.82, 1.84, 0.93, 0.40),
    (-0.75, 1.86, 0.92, 0.42),
    (-0.45, 1.81, 0.90, 0.45),
    (-0.15, 1.71, 0.90, 0.46),
    (0.15, 1.60, 0.93, 0.44),
    (0.45, 1.49, 0.95, 0.41),
    (0.72, 1.40, 0.92, 0.39),
    (0.92, 1.34, 0.90, 0.34),
    (1.06, 1.25, 0.94, 0.25),
    (1.14, 1.12, 1.00, 0.10),
]

# Head (HL 0.62 m), in head lengths: long and deep, deepest at the jaw angle, a slightly convex
# forehead, a long rounded muzzle as wide as deep, a prehensile upper lip.
SKULL = [
    (-0.05, 0.10, -0.10, 0.10, 2.0, 0.2, 0.2),
    (0.05, 0.20, -0.24, 0.18, 2.0, 0.25, 0.2),
    (0.18, 0.235, -0.32, 0.215, 2.0, 0.30, 0.25),
    (0.32, 0.240, -0.31, 0.205, 2.1, 0.34, 0.30),
    (0.46, 0.215, -0.25, 0.165, 2.2, 0.30, 0.20),
    (0.60, 0.185, -0.205, 0.140, 2.3, 0.24, 0.10),
    (0.75, 0.165, -0.180, 0.132, 2.4, 0.20, 0.05),
    (0.88, 0.155, -0.170, 0.135, 2.4, 0.18, 0.05),
    (0.97, 0.135, -0.150, 0.130, 2.3, 0.18, 0.05),
    (1.03, 0.080, -0.090, 0.090, 2.1, 0.12, 0.0),
]
JAW = [
    (0.08, -0.05, -0.34, 0.19, 2.0, 0.2, 0.40),
    (0.28, -0.12, -0.35, 0.165, 2.0, 0.1, 0.40),
    (0.50, -0.16, -0.27, 0.12, 2.2, 0.05, 0.35),
    (0.72, -0.165, -0.225, 0.10, 2.3, 0.0, 0.30),
    (0.88, -0.165, -0.215, 0.09, 2.3, 0.0, 0.30),
    (0.96, -0.16, -0.195, 0.05, 2.0, 0.0, 0.3),
]
EYE_T, EYE_U = 0.33, 0.10
COAT = (0.36, 0.28, 0.21)
DARK = (0.05, 0.04, 0.035)
PALE = (0.70, 0.63, 0.53)
EAR_IN = (0.62, 0.52, 0.44)
NECK = (0.46, 0.30, 0.20)


# ---------------------------------------------------------------- chalicothere body

def _claw(b, root, dirn, length, r, bend, col):
    """A big, laterally compressed, curved claw (keratin sheath), tapering to a point."""
    b.add(q.bent_tube(root, dirn, length, r, bend, steps=7, tip_r=r * 0.08, flat=1.8), col)


def leg_front(b, L, x, stride):
    """Long front leg: heavy shoulder and triceps, long forearm, slim cannon, and a broad
    three-toed forefoot walking on the pads of the toes, the big claws hyperextended up and
    forward, clear of the ground (Coombs 1983; schizotheriine forefoot)."""
    c = q.colour_of(L.s, q.COAT)
    lc = q.colour_of(L.s, q.LEG)
    y0 = P["shoulder_y"]
    ht = P["withers"]
    top = Vector((x * 0.45, y0 + 0.02, ht * 0.80))
    elbow = Vector((x * 0.95, y0 + 0.06, ht * P["elbow"]))
    carpus = Vector((x * 1.0, y0 + stride * 0.6 - 0.02, ht * 0.21))
    fet = Vector((x, y0 + stride - 0.02, ht * 0.075))
    r = P["leg_r"]
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45) + Vector((-x * 0.15, 0.02, 0))), (r * 1.25, r * 1.9, ht * 0.20)), c)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.25) + Vector((0, 0.01, 0))), (r * 0.95, r * 1.05, ht * 0.15)), c)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.5)), tuple(carpus), tuple(fet)],
                  [r * 1.3, r * 0.95, r * 0.72, r * 0.62, r * 0.66], sides=14), c)
    # the forefoot: a broad, rounded digit mass resting on the flexed toes
    foot = Vector((x, fet.y - r * 0.40, r * 0.55))
    b.add(nh.ellipsoid(tuple(foot), (r * 1.05, r * 1.25, r * 0.65)), lc)
    for k, a in enumerate((-0.45, 0.0, 0.45)):
        toe = foot + Vector((a * r * 1.5, -r * 0.95, -r * 0.08))
        b.add(nh.ellipsoid(tuple(toe), (r * 0.38, r * 0.52, r * 0.45)), lc)
        ln = r * (1.75 if k == 1 else 1.45)
        # claws hyperextended: lifted clear of the ground, curving up and forward over the toes
        _claw(b, toe + Vector((0, -r * 0.40, r * 0.20)), (a * 0.25, -0.85, 0.55), ln * 1.1, r * 0.32, (0, -0.5, -1.3),
              q.colour_of(L.s, q.HOOFC))


def leg_hind(b, L, x, stride):
    """Shorter hind leg: big rump and thigh, stifle at the flank, hock low, a short broad
    three-toed foot nearly flat on the ground with small blunt claws."""
    c = q.colour_of(L.s, q.COAT)
    lc = q.colour_of(L.s, q.LEG)
    y0 = P["hip_y"]
    hh = P["rump"]
    r = P["leg_r"] * 1.25
    hip = Vector((x * 0.45, y0 + 0.02, hh * 0.86))
    stifle = Vector((x * 0.95, y0 - 0.16 + stride * 0.15, hh * 0.56))
    hock = Vector((x, y0 + 0.14 + stride * 0.5, hh * 0.25))
    foot = Vector((x, hock.y - 0.10, r * 0.40))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.40) + Vector((-x * 0.15, 0.06, 0))), (r * 1.45, r * 2.3, hh * 0.30)), c)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.32) + Vector((0, 0.03, 0))), (r * 0.95, r * 1.25, hh * 0.17)), c)
    b.add(nh.ellipsoid(tuple(Vector((x * 0.75, stifle.y + 0.06, hh * 0.64))), (r * 1.2, r * 1.5, r * 1.0)), c)   # flank fold
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(foot + Vector((0, 0.03, r * 0.3)))],
                  [r * 1.4, r * 1.0, r * 0.75, r * 0.62, r * 0.62], sides=14), c)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, r * 0.45, r * 0.15))), (r * 0.45, r * 0.5, r * 0.55)), c)   # hock point
    b.add(nh.ellipsoid(tuple(foot + Vector((0, -r * 0.35, 0))), (r * 0.85, r * 1.25, r * 0.48)), lc)
    for a in (-0.45, 0.0, 0.45):
        toe = foot + Vector((a * r * 1.2, -r * 1.35, -r * 0.1))
        b.add(nh.ellipsoid(tuple(toe), (r * 0.30, r * 0.40, r * 0.30)), lc)
        _claw(b, toe + Vector((0, -r * 0.2, r * 0.05)), (a * 0.25, -1.0, -0.25), r * 0.55, r * 0.18, (0, 0, -0.9),
              q.colour_of(L.s, q.HOOFC))


def neck_head(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    nr = P["neck_r"]
    b.add(nh.tube([tuple(n0 - L.neck_dir * 0.12 + Vector((0, 0.05, -0.08))), tuple(n0.lerp(n1, 0.45) + Vector((0, 0, 0.02))),
                   tuple(n1)], [nr[0], (nr[0] + nr[1]) * 0.5, nr[1]], sides=18, scale_xy=(0.78, 1.0)), c)
    HL = s.head_len
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), SKULL, sides=30, steps=3), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), JAW, sides=22, steps=3), c)
    for sx in (-1, 1):
        # masseter over the deep jaw angle; orbit rim over the small eye; nostril wing; lip pad
        b.add(nh.ellipsoid(tuple(_hp(L, 0.22, sx * 0.15, -0.16)), (0.07 * HL, 0.16 * HL, 0.14 * HL)), c)
        b.add(nh.ellipsoid(tuple(_hp(L, EYE_T - 0.01, sx * 0.15, EYE_U + 0.05)), (0.04 * HL, 0.09 * HL, 0.035 * HL)), c)
        b.add(nh.ellipsoid(tuple(_hp(L, 0.93, sx * 0.075, 0.04)), (0.045 * HL, 0.08 * HL, 0.05 * HL)), c)
        b.add(nh.ellipsoid(tuple(_hp(L, 0.98, sx * 0.05, -0.09)), (0.06 * HL, 0.07 * HL, 0.07 * HL)), c)
    b.add(nh.ellipsoid(tuple(_hp(L, 0.90, 0, -0.205)), (0.075 * HL, 0.10 * HL, 0.045 * HL)), c)   # lower lip / chin
    b.add(nh.ellipsoid(tuple(_hp(L, 0.0, 0, 0.0) + L.neck_dir * 0.02), (0.17 * HL, 0.16 * HL, 0.20 * HL)), c)  # poll / nape
    b.add(nh.ellipsoid(tuple(_hp(L, 0.10, 0, -0.26)), (0.13 * HL, 0.16 * HL, 0.12 * HL)), c)                    # throat latch


def tail(b, L):
    c = q.colour_of(L.s, q.COAT)
    end = TRUNK[-1]
    root = Vector((0, end[0] - 0.06, end[1] - 0.02))
    tl = P["tail"]
    pts = [root, root + Vector((0, tl * 0.25, -tl * 0.12)), root + Vector((0, tl * 0.42, -tl * 0.40)),
           root + Vector((0, tl * 0.50, -tl * 0.70)), root + Vector((0, tl * 0.52, -tl * 0.95))]
    b.add(nh.tube([tuple(p) for p in pts], [tl * 0.16, tl * 0.14, tl * 0.11, tl * 0.09, tl * 0.04], sides=12), c)


def extra(b, L):
    """Withers / shoulder hump and the deep, rounded brisket between the forelegs."""
    c = q.colour_of(L.s, q.COAT)
    y0, ht = P["shoulder_y"], P["withers"]
    b.add(nh.ellipsoid((0, y0 - 0.10, ht * 0.62), (P["girth"] * 0.55, 0.16, ht * 0.11)), c)


def face_details(mb, L, surf):
    s = L.s
    HL, F, U, X = s.head_len, L.F, L.U, Vector((1, 0, 0))
    for sx in (-1, 1):
        o = _hp(L, 0.07, sx * 0.15, 0.20)
        p, n = surf.near(o)
        bm, col = _ear(p - n * 0.01, (sx * 0.55, 0.35, 1.0), (sx * 0.6, -1.0, 0.0), P["ear"], P["ear"] * 0.34,
                       P["ear"] * 0.12, P["ear"] * 0.05, tuple(x * 0.8 for x in COAT), EAR_IN)
        mb.add(bm, col)
        # nostril: a dark comma on the side-front of the nose
        p, n = surf.hit(_hp(L, 0.9, sx * 0.05, 0.03), tuple(F + X * sx * 0.6))
        up = (U - n * U.dot(n)).normalized()
        side = up.cross(n).normalized()
        rot = Matrix((side, up, n)).transposed() @ Matrix.Rotation(-sx * 0.6, 3, 'Z')
        mb.add(nh.ellipsoid(tuple(p - n * HL * 0.004), (HL * 0.018, HL * 0.045, HL * 0.012), subdivisions=2, rotation=rot), DARK)
        pts = []
        for t in (0.99, 0.94, 0.86, 0.77, 0.68, 0.62):
            pp, nn = surf.near(_hp(L, t, sx * 0.14, _mouth(t)))
            pts.append(pp - nn * HL * 0.001)
        mb.add(nh.tube([tuple(p) for p in pts], [HL * w for w in (0.004, 0.006, 0.007, 0.007, 0.006, 0.003)], sides=6), DARK)


def _mouth(t):
    return -0.165 + 0.02 * nh.smoothstep(0.95, 1.02, t) - 0.01 * nh.smoothstep(0.80, 0.62, t)


_set_eye = q.set_eye


def set_eye(mb, at, out, r, skin, forward, iris=None):
    """Small dark eye set well back under a bony rim."""
    out = Vector(out).normalized()
    _set_eye(mb, Vector(at) - out * r * 0.2, out, r, skin, forward, iris=(0.12, 0.08, 0.05))


def colours(co, n, c, s):
    """Dark brown body, reddish-brown neck, pale stripe from the eye down the nose, pale lips
    and lower face, darker lower legs."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if -0.15 < t < 1.2 and abs(u) < 0.45 and abs(d.x) < 0.25:
        stripe = max(0.0, 1.0 - abs((u - 0.12 + 0.05 * (t - EYE_T)) / 0.06)) * nh.smoothstep(0.25, 0.40, t) \
            * nh.smoothstep(0.85, 0.70, t) * nh.smoothstep(0.08, 0.12, w)
        low = nh.smoothstep(-0.10, -0.20, u) * nh.smoothstep(0.35, 0.55, t)
        lips = nh.smoothstep(0.88, 0.98, t) * nh.smoothstep(-0.05, -0.12, u)
        c = nh.lerp(c, (0.20, 0.16, 0.13), 0.75 * nh.smoothstep(0.40, 0.7, t))   # dark nose band
        c = nh.lerp(c, (0.80, 0.74, 0.64), min(1.0, stripe * 0.95 + low * 0.6 + lips * 0.7))
        if 0.6 < t < 1.02 and w > 0.06:
            k = 1.0 - min(1.0, abs(u - _mouth(t)) / 0.02)
            c = nh.lerp(c, DARK, 0.85 * max(0.0, k))
        return c
    if co.y < P["shoulder_y"] - 0.15 and co.z > 1.1:     # reddish neck
        c = nh.lerp(c, NECK, 0.6)
    if co.z < 0.55:
        c = nh.lerp(c, (0.20, 0.16, 0.13), 0.7 * nh.smoothstep(0.55, 0.30, co.z))
    return c


class Layout(q.Layout):
    """The builder's layout with this species' neck root and neck direction."""
    def __init__(self, s):
        super().__init__(s)
        self.neck0 = Vector(P["neck0"])
        self.neck_dir = Vector(P["neck_dir"]).normalized()
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4


SPEC = q.Spec(
    name="MoropusElatus",
    leg_f=0.92, leg_h=1.0, length=P["hip_y"] - P["shoulder_y"], girth=(P["girth"], 0.45),
    stride=0.16,
    neck_len=0.62, neck_r=P["neck_r"],
    head_len=0.62, head_r=(0.10, 0.12), snout_r=(0.05, 0.05), head_pitch=50, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.12 / 0.62), eye_r=0.030, ears="none",
    tail_len=0.0,
    coat=COAT, dark=(0.24, 0.19, 0.15), pale=PALE, leg_col=(0.22, 0.18, 0.15),
    hoof_col=(0.16, 0.14, 0.12), countershade=0.55, shag=0.008,
    pattern=colours, voxel=0.024, max_tris=6600,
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
