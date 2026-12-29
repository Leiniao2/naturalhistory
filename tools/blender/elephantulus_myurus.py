"""
Procedural Elephantulus myurus (eastern rock elephant shrew / sengi; living, southern Africa)
for map colonies.

A 60 g, mouse-sized afrothere (tools/dossiers/animals/elephantulus_myurus.md): head and body
11-13 cm, a thin tail slightly longer; a compact, hunched, egg-shaped body highest over the
hips; short forelegs and long, slender hind legs with long feet (hind foot ~0.3 of head-body),
standing up on its toes; a big head (~0.35 of head-body with the snout) with large, bulging,
lateral eyes ringed in white, large upright oval ears (~0.7 of the head), and a long, thin,
tapering, slightly drooping flexible snout with a dark tip and long whiskers. Grizzled grey-buff
back, white underparts and feet, a rufous-buff patch behind the ears (HMW; Commons photos of
E. myurus and E. rupestris).

The model is built at 4x life size (the game rescales by sizeCm); everything species-specific is
built here and swapped into nh_neo_quad for this process only (it was nh_vg_small's generic
small-afrothere body). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/elephantulus_myurus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ElephantulusMyurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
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



# ---------------------------------------------------------------- measurements (4x life size)

# Trunk (y, z top, z bottom, half width): a compact egg, back arching up to the hips.
TRUNK = [
    (-0.170, 0.160, 0.112, 0.030),
    (-0.152, 0.186, 0.086, 0.056),
    (-0.112, 0.202, 0.072, 0.069),
    (-0.050, 0.217, 0.067, 0.076),
    (0.020, 0.230, 0.069, 0.079),
    (0.080, 0.234, 0.074, 0.078),
    (0.130, 0.226, 0.084, 0.071),
    (0.165, 0.206, 0.100, 0.056),
    (0.190, 0.181, 0.120, 0.035),
    (0.202, 0.160, 0.136, 0.012),
]


def _droop(rows, start=0.62, k=0.10):
    """Lower the snout rows beyond `start` so the tip droops a little."""
    out = []
    for r in rows:
        t, top, bot = r[0], r[1], r[2]
        d = k * max(0.0, t - start) ** 1.5
        out.append((t, top - d, bot + d) + tuple(r[3:]))
    return out


# Head (HL 0.22 at 4x: ~5.5 cm with the snout) in head lengths: a domed, rounded cranium, the eye
# at 0.30, then a long, slender snout tapering to a fine, flexible, drooping tip.
SKULL = _droop([
    (-0.04, 0.10, -0.08, 0.10, 2.0, 0.2, 0.2),
    (0.05, 0.20, -0.16, 0.20, 2.0, 0.25, 0.2),
    (0.18, 0.25, -0.19, 0.24, 2.0, 0.30, 0.25),
    (0.32, 0.24, -0.18, 0.22, 2.1, 0.32, 0.30),
    (0.44, 0.19, -0.15, 0.16, 2.2, 0.30, 0.25),
    (0.55, 0.12, -0.10, 0.10, 2.2, 0.20, 0.15),
    (0.66, 0.075, -0.07, 0.062, 2.1, 0.10, 0.05),
    (0.78, 0.052, -0.050, 0.042, 2.0, 0.05, 0.0),
    (0.90, 0.037, -0.036, 0.031, 2.0, 0.0, 0.0),
    (1.00, 0.029, -0.029, 0.025, 2.0, 0.0, 0.0),
    (1.04, 0.016, -0.016, 0.015, 2.0, 0.0, 0.0),
])
JAW = [
    (0.15, -0.04, -0.17, 0.17, 2.0, 0.2, 0.40),
    (0.30, -0.07, -0.16, 0.13, 2.0, 0.1, 0.40),
    (0.45, -0.08, -0.13, 0.08, 2.0, 0.05, 0.35),
    (0.56, -0.07, -0.10, 0.04, 2.0, 0.0, 0.3),
]
EYE_T, EYE_U = 0.30, 0.075
COAT = (0.55, 0.50, 0.42)
BACK = (0.42, 0.38, 0.32)
WHITE = (0.93, 0.91, 0.86)
RUFOUS = (0.72, 0.48, 0.28)
DARK = (0.07, 0.06, 0.05)
EAR_OUT = (0.50, 0.42, 0.36)
EAR_IN = (0.78, 0.62, 0.55)


def _paw(b, L, heel, toe, r):
    lc = q.colour_of(L.s, q.LEG)
    b.add(nh.tube([tuple(heel), tuple(heel.lerp(toe, 0.6)), tuple(toe)], [r * 1.0, r * 0.9, r * 0.75], sides=8,
                  scale_xy=(1.1, 0.7)), lc)
    for a in (-0.45, 0.0, 0.45):
        tip = toe + Vector((a * r * 1.3, -r * 0.9, -r * 0.1))
        b.add(nh.ellipsoid(tuple(tip), (r * 0.30, r * 0.50, r * 0.28)), lc)


def leg_front(b, L, x, stride):
    """Short, thin forelegs."""
    c = q.colour_of(L.s, q.COAT)
    y0 = -0.120
    top = Vector((x * 0.40, y0, 0.135))
    elbow = Vector((x * 0.95, y0 + 0.012, 0.085))
    wrist = Vector((x, y0 + stride * 0.6 - 0.006, 0.018))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.5)), (0.018, 0.024, 0.035)), c)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(wrist)], [0.019, 0.012, 0.0105], sides=10), c)
    b.add(nh.tube([tuple(wrist), tuple(wrist + Vector((0, -0.010, -0.012)))], [0.0105, 0.0095], sides=10), c)
    _paw(b, L, wrist + Vector((0, 0.004, -0.010)), wrist + Vector((0, -0.020, -0.013)), 0.0095)


def leg_hind(b, L, x, stride):
    """Long, slender hind legs with long feet, standing up on the toes."""
    c = q.colour_of(L.s, q.COAT)
    y0 = 0.115
    hip = Vector((x * 0.50, y0, 0.175))
    knee = Vector((x * 1.0, y0 - 0.045 + stride * 0.15, 0.105))
    hock = Vector((x, y0 + 0.065 + stride * 0.5, 0.045))
    toe = Vector((x, hock.y - 0.085, 0.006))
    b.add(nh.ellipsoid(tuple(hip.lerp(knee, 0.45) + Vector((-x * 0.1, 0.010, 0))), (0.030, 0.045, 0.050)), c)
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.30)), (0.013, 0.018, 0.030)), c)
    b.add(nh.tube([tuple(hip), tuple(knee), tuple(knee.lerp(hock, 0.5)), tuple(hock)], [0.028, 0.016, 0.0115, 0.0105],
                  sides=10), c)
    _paw(b, L, hock, toe, 0.0095)


def neck_head(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 - L.neck_dir * 0.03), tuple(n0.lerp(n1, 0.5)), tuple(n1)], [0.055, 0.048, 0.042], sides=16,
                  scale_xy=(0.9, 1.0)), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), SKULL, sides=28, steps=3), c)
    b.add(_loft(lambda t, x, u: _hp(L, t, x, u), JAW, sides=20, steps=3), c)
    for sx in (-1, 1):
        # the bulging orbit: the big eye sits proud of the head side
        b.add(nh.ellipsoid(tuple(_hp(L, EYE_T, sx * 0.19, EYE_U)), (0.06 * HL, 0.085 * HL, 0.08 * HL)), c)
    b.add(nh.ellipsoid(tuple(_hp(L, 0.0, 0, 0.02) + L.neck_dir * 0.004), (0.15 * HL, 0.14 * HL, 0.16 * HL)), c)


def tail(b, L):
    """A thin tail, slightly longer than head and body, trailing back and down."""
    c = q.colour_of(L.s, q.COAT)
    root = Vector((0, 0.195, 0.150))
    pts, d = [root], Vector((0, 1, -0.35)).normalized()
    for dz in (-0.05, 0.05, 0.12, 0.12, 0.08, 0.04, 0.02, 0.0, -0.02, -0.02):
        d = (d + Vector((0, 0, dz))).normalized()
        pts.append(pts[-1] + d * 0.055)
    rr = [0.013, 0.010, 0.0085, 0.0075, 0.007, 0.0065, 0.006, 0.0055, 0.005, 0.0045, 0.0025]
    b.add(nh.tube([tuple(p) for p in pts], rr, sides=8), c)


def extra(b, L):
    pass


def face_details(mb, L, surf):
    """Large upright oval ears, a dark snout tip with nostrils, long whiskers."""
    s = L.s
    HL, F, U, X = s.head_len, L.F, L.U, Vector((1, 0, 0))
    for sx in (-1, 1):
        o = _hp(L, 0.12, sx * 0.17, 0.20)
        p, n = surf.near(o)
        bm, col = _ear(p - n * 0.002, (sx * 0.30, 0.25, 1.0), (sx * 0.30, -1.0, 0.05), 0.46 * HL, 0.20 * HL, 0.055 * HL,
                       0.012 * HL, EAR_OUT, EAR_IN)
        mb.add(bm, col)
    tip, _n = surf.hit(_hp(L, 0.9, 0, 0.0 - 0.10 * 0.28 ** 1.5), F)
    mb.add(nh.ellipsoid(tuple(tip - F * 0.002), (0.0085, 0.006, 0.007), subdivisions=2), (0.20, 0.13, 0.13))
    for sx in (-1, 1):
        for k in range(4):
            root, nn = surf.near(_hp(L, 0.70 + k * 0.04, sx * 0.05, -0.01 - k * 0.012))
            end = root + Vector((sx * 0.09, 0.03 - k * 0.012, -0.015 + k * 0.012))
            mb.add(nh.tube([tuple(root - nn * 0.001), tuple(end)], [0.0011, 0.0], sides=3), (0.12, 0.11, 0.10))
        root, nn = surf.near(_hp(L, EYE_T - 0.02, sx * 0.14, EYE_U + 0.12))
        mb.add(nh.tube([tuple(root), tuple(root + Vector((sx * 0.05, 0.03, 0.05)))], [0.0010, 0.0], sides=3),
               (0.12, 0.11, 0.10))


def colours(co, n, c, s):
    """Grizzled grey-buff back, white belly, feet and throat, bold white eye ring, a rufous patch
    behind the ear, a darker snout top."""
    L = _L
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if -0.25 < t < 1.2 and abs(u) < 0.45 and abs(d.x) < 0.07:
        r = math.hypot((t - EYE_T) / 1.0, (u - EYE_U) / 1.0)
        c = nh.lerp(c, WHITE, 0.95 * nh.smoothstep(0.125, 0.105, r) * nh.smoothstep(0.12, 0.17, w))
        c = nh.lerp(c, WHITE, 0.8 * nh.smoothstep(-0.05, -0.12, u) * nh.smoothstep(0.2, 0.35, t))
        patch = max(0.0, 1.0 - math.hypot((t + 0.02) / 0.12, (u - 0.10) / 0.12)) * nh.smoothstep(0.10, 0.16, w)
        c = nh.lerp(c, RUFOUS, 0.8 * min(1.0, patch * 1.5))
        if t > 0.5 and u > -0.01:
            c = nh.lerp(c, BACK, 0.5)
        return c
    if n.z > 0.2:
        c = nh.lerp(c, BACK, 0.5 * nh.smoothstep(0.2, 0.7, n.z))
        k = max(0.0, noise.noise(Vector(co) * 120.0))
        c = nh.lerp(c, (0.22, 0.20, 0.17), 0.35 * k)
    if n.z < -0.15 and co.z > 0.06:
        c = nh.lerp(c, WHITE, 0.85 * nh.smoothstep(-0.15, -0.5, n.z))
    if co.z < 0.07:   # thin grey legs and feet
        c = nh.lerp(c, (0.40, 0.38, 0.36), 0.8 * nh.smoothstep(0.07, 0.03, co.z))
    return c


_set_eye = q.set_eye


def set_eye(mb, at, out, r, skin, forward, iris=None):
    """Large, bulging, nearly black eye."""
    out = Vector(out).normalized()
    _set_eye(mb, Vector(at) - out * r * 0.05, out, r, skin, forward, iris=(0.05, 0.04, 0.035))


class Layout(q.Layout):
    """The builder's layout with this species' short neck."""
    def __init__(self, s):
        super().__init__(s)
        self.neck0 = Vector((0, -0.160, 0.170))
        self.neck_dir = Vector((0, -0.92, 0.20)).normalized()
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4


SPEC = q.Spec(
    name="ElephantulusMyurus",
    leg_f=0.08, leg_h=0.10, length=0.235, girth=(0.075, 0.08),
    stride=0.02,
    neck_len=0.05, neck_r=(0.05, 0.04),
    head_len=0.22, head_r=(0.04, 0.04), snout_r=(0.01, 0.01), head_pitch=10, jaw=0.0,
    eye_t=EYE_T, eye_u=EYE_U / (0.04 / 0.22), eye_r=0.021, ears="none",
    tail_len=0.0,
    coat=COAT, dark=BACK, pale=WHITE, leg_col=(0.40, 0.38, 0.36),
    countershade=0.4, shag=0.0015,
    pattern=colours, voxel=0.0030, max_tris=3500,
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
