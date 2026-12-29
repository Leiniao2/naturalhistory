"""
Procedural Ekorus ekakeran (Late Miocene, ~6 Ma, Lothagam, Kenya) for map colonies: a wolf-sized
(~44 kg, ~60 cm at the shoulder) hypercarnivorous mustelid known from a nearly complete skeleton
(KNM-LT 23125, Werdelin 2003), with long, leopard-like legs on short, stout feet - a running and
stalking weasel, not a short-legged one (tools/dossiers/animals/ekorus_ekakeran.md).

Built from the skeleton's proportions fleshed out like a long-legged tayra / honey badger: a deep
chest and lean waist on long limbs (chest floor ~0.55 of shoulder height), semi-digitigrade feet
with five short blunt-clawed toes; a short neck carrying a broad, short-faced mustelid head level
with the back - wide cheeks, small eyes, small round ears set low, a black nose pad; a medium tail
(inferred). Coat (inferred from Mellivorinae/Guloninae relatives): dark brown with blackish legs, a
grizzled paler head, nape and back, and a pale throat.

Species-specific lofted build, self-contained in this script; nh_neo_quad is no longer used.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ekorus_ekakeran.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EkorusEkakeran.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "EkorusEkakeran"
REAL_HB = 1.0           # head and body, m (shoulder 0.6 m)
SMOOTH = 14
BACK_K = 0.20
EAR_ROUND = 2.6

# Head frame (head-and-body lengths): occiput point, length, pitch down
HEAD_BASE = (0.0, -0.30, 0.625)
HEAD_LEN = 0.19
HEAD_PITCH = 12.0
# ---------------------------------------------------------------- shared-by-copy loft kit
# (species-local: lofted trunk / skull / jaw sections, cupped ears, paws, eyes, painted coat;
# everything in head-and-body lengths (HB = 1), scaled to metres at the end)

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
    """Closed loft of superelliptic sections. rows: (t, top, bottom, half width, n, kt, kb):
    top / bottom are signed offsets from the axis, kt / kb narrow the section toward its top /
    bottom (an egg or a keel), n > 2 squares it a little. place(t, x, u) -> point."""
    bm = bmesh.new()
    rings = []
    for t, top, bot, w, n, kt, kb in _catmull(rows, steps):
        ring = []
        zc, hh = (top + bot) / 2, (top - bot) / 2
        for k in range(sides):
            a = k / sides * math.tau
            zz = _sgnpow(math.sin(a), 2.0 / n)
            cc = _sgnpow(math.cos(a), 2.0 / n)
            ww = w * (1.0 - kt * max(0.0, zz) ** 2 - kb * max(0.0, -zz) ** 2)
            ring.append(bm.verts.new(Vector(place(t, cc * ww, zc + zz * hh))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _ear(base, up, front, H, W, D, T):
    """Cupped ear shell, hollow facing `front`; returns (bmesh, inside(co, n) -> 0..1)."""
    up = Vector(up).normalized()
    front = (Vector(front) - up * Vector(front).dot(up)).normalized()
    side = up.cross(front).normalized()
    nu, nv = 9, 8
    bm = bmesh.new()

    def wid(u):
        return W * max(0.0, 1.0 - u ** EAR_ROUND) ** 0.55 * (0.75 + 0.5 * u * (1 - u) * 2)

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

    def inside(co, n):
        d = Vector(co) - Vector(base)
        u = max(0.0, d.dot(up) / H)
        v = abs(d.dot(side)) / max(wid(min(u, 0.99)), 1e-4)
        if n.dot(front) > 0.2:
            return nh.smoothstep(0.95, 0.55, v) * nh.smoothstep(0.95, 0.7, u)
        return 0.0
    return bm, inside


PITCH = math.radians(HEAD_PITCH)
HF = Vector((0, -math.cos(PITCH), -math.sin(PITCH)))   # head axis, occiput -> nose
HU = Vector((0, -math.sin(PITCH), math.cos(PITCH)))
X = Vector((1, 0, 0))


def hp(t, w=0.0, u=0.0):
    """Point in the head frame: t along the axis (occiput 0, nose 1), w sideways, u up; head lengths."""
    return Vector(HEAD_BASE) + HF * (t * HEAD_LEN) + X * (w * HEAD_LEN) + HU * (u * HEAD_LEN)


def body_loft(rows, sides=28):
    """Trunk / neck: egg sections (y, z top, z bottom, half width), narrower over the spine."""
    bm = bmesh.new()
    rings = []
    for y, zt, zb, hw in _catmull([tuple(r) for r in rows], 3):
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - BACK_K * max(0.0, sa) ** 1.6 + 0.03 * max(0.0, -sa))
            ring.append(bm.verts.new((ca * w, y, zc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def limb(b, joints, radii, sx, muscles=()):
    """A leg through its joints (x mirrored by sx) with muscle bellies (centre, radii)."""
    P = [Vector((sx * p[0], p[1], p[2])) for p in joints]
    b.add(nh.tube([tuple(p) for p in P], radii, sides=14), (1, 1, 1))
    for c, r in muscles:
        b.add(nh.ellipsoid((sx * c[0], c[1], c[2]), r, subdivisions=3), (1, 1, 1))
    return P


def paw(b, claws, heel, ball, r, sx, toes=5, spread=1.6, toe_len=1.0, thumb=False, claw_len=0.75, flat=0.7):
    """Sole from heel to ball, `toes` toes fanned in front with claws; thumb: inner toe set apart."""
    heel, ball = Vector(heel), Vector(ball)
    heel.x *= sx
    ball.x *= sx
    fwd = (ball - heel).normalized()
    side = X
    b.add(nh.tube([tuple(heel), tuple(heel.lerp(ball, 0.6)), tuple(ball)], [r * 0.85, r * 0.95, r * 0.9], sides=12,
                  scale_xy=(1.15, flat)), (1, 1, 1))
    offs = [(-1 + 2 * i / (toes - 1)) if toes > 1 else 0 for i in range(toes)]
    for i, a in enumerate(offs):
        inner = (a * sx < 0)
        ln = r * toe_len * (1.0 - abs(a) * 0.35)
        base = ball + side * (a * r * spread * 0.6)
        if thumb and i == (0 if sx > 0 else toes - 1):
            base = heel.lerp(ball, 0.7) + side * (-sx * r * 1.2)
            d = (fwd - side * sx * 0.9).normalized()
        else:
            d = (fwd + side * a * 0.35).normalized()
        tip = base + d * ln + Vector((0, 0, -r * 0.25))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.5)), tuple(tip)], [r * 0.40, r * 0.36, r * 0.30], sides=8),
              (1, 1, 1))
        claws.append((tip + d * r * 0.15, (d + Vector((0, 0, -0.7))).normalized(), r * claw_len))


def set_eye(mb, surf, t, u, r, out_bias, skin, iris, sink=0.15):
    """Eye seated on the head surface at (t, u) each side, looking out (+ out_bias forward)."""
    for sx in (-1, 1):
        o = hp(t, 0, u)
        p, n = surf.hit(o, (sx, 0, 0))
        n = (Vector(n) + HF * out_bias).normalized()
        _neo_eye(mb, p - n * r * sink, n, r, skin, HF, iris=iris)


class Surf:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def hit(self, o, d):
        loc, nrm, _i, _d = self.tree.ray_cast(Vector(o), Vector(d).normalized())
        if loc is None:
            loc, nrm, _i, _d = self.tree.find_nearest(Vector(o))
        return loc, nrm

    def near(self, p):
        loc, nrm, _i, _d = self.tree.find_nearest(Vector(p))
        return loc, nrm


def fuse_shag(b, voxel, max_tris, shag, mask=None):
    fused = b.fuse(voxel=voxel, smooth=SMOOTH, smooth_factor=0.6, max_tris=max_tris)
    fused.normal_update()
    if shag > 0:
        for v in fused.verts:
            if v.co.z < 0.02:
                continue
            a = shag * (0.6 + 0.4 * noise.noise(v.co * 40.0)) * max(0.0, noise.noise(Vector((v.co.x * 90, v.co.y * 90, v.co.z * 30))))
            if mask:
                a *= mask(v.co)
            v.co += v.normal * a
        fused.normal_update()
    return fused


def paint(fused, fn):
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = fn(l.vert.co, l.vert.normal)
            l[col] = (c[0], c[1], c[2], 1.0)


def finish(mb, name, real_hb):
    """Scale to metres, ground, report mapHip."""
    bm = mb.bm
    bmesh.ops.scale(bm, vec=(real_hb, real_hb, real_hb), verts=bm.verts)
    obj = mb.to_object(name)
    nh.ground_to_zero(obj)
    return obj




# ---------------------------------------------------------------- measurements (head-and-body = 1)

# Trunk (y, z top, z bottom, half width): withers 0.60 (Werdelin 2003: 60 cm), deep chest to 0.33,
# tucked waist, level back, rump rounding off over a medium tail.
TRUNK = [
    (-0.330, 0.640, 0.470, 0.060),
    (-0.270, 0.645, 0.420, 0.085),
    (-0.200, 0.650, 0.350, 0.115),
    (-0.110, 0.640, 0.325, 0.128),
    (0.020, 0.630, 0.350, 0.120),
    (0.170, 0.640, 0.390, 0.112),
    (0.310, 0.640, 0.410, 0.115),
    (0.420, 0.610, 0.445, 0.100),
    (0.485, 0.570, 0.490, 0.055),
    (0.505, 0.540, 0.510, 0.015),
]

# Head (head lengths): broad flat mustelid skull, wide zygomatic arches behind a small eye, short
# deep muzzle ("face short, felid-like teeth").
SKULL = [
    (-0.06, 0.15, -0.15, 0.17, 2.0, 0.20, 0.20),
    (0.10, 0.29, -0.27, 0.31, 2.0, 0.30, 0.20),
    (0.28, 0.325, -0.29, 0.39, 2.0, 0.40, 0.25),
    (0.46, 0.29, -0.26, 0.34, 2.1, 0.40, 0.25),
    (0.60, 0.225, -0.22, 0.26, 2.2, 0.30, 0.15),
    (0.72, 0.18, -0.195, 0.19, 2.4, 0.25, 0.10),
    (0.85, 0.16, -0.17, 0.165, 2.5, 0.22, 0.10),
    (0.95, 0.135, -0.14, 0.14, 2.5, 0.15, 0.05),
    (1.0, 0.09, -0.095, 0.10, 2.4, 0.10, 0.00),
]
JAW = [
    (0.22, -0.10, -0.30, 0.26, 2.0, 0.10, 0.45),
    (0.45, -0.10, -0.27, 0.20, 2.1, 0.05, 0.40),
    (0.70, -0.11, -0.22, 0.15, 2.2, 0.00, 0.35),
    (0.88, -0.10, -0.19, 0.12, 2.2, 0.00, 0.30),
    (0.95, -0.10, -0.16, 0.07, 2.0, 0.00, 0.30),
]
HEAD_LUMPS = [((0.30, 0.25, -0.10), (0.13, 0.17, 0.13)),     # masseter / cheek
              ((0.03, 0.0, 0.03), (0.17, 0.15, 0.17))]       # nape into the neck
EYE_T, EYE_U, EYE_R, EYE_FWD, EYE_SINK = 0.58, 0.17, 0.058, 0.9, 0.5
EYE_COL = (0.10, 0.06, 0.03)
NOSE_U, NOSE_R = 0.01, 0.07
EAR_T, EAR_W, EAR_U = 0.25, 0.30, 0.25
EAR_H, EAR_WID, EAR_TILT = 0.17, 0.15, 0.7
MOUTH_T = (0.96, 0.88, 0.78, 0.66, 0.56)
MOUTH_U = lambda t: -0.105 + 0.03 * nh.smoothstep(0.66, 0.56, t)   # noqa: E731
WHISKERS, WHISKER_LEN = 3, 0.30
VOXEL, MAX_TRIS, SHAG = 0.0075, 7800, 0.006
STRIDE = 0.06

COAT = (0.30, 0.22, 0.155)
DARK = (0.11, 0.09, 0.075)
GRIZ = (0.60, 0.53, 0.44)
PALE = (0.62, 0.55, 0.44)
NOSE_COL = (0.05, 0.045, 0.045)
EAR_OUT = (0.45, 0.39, 0.32)
EAR_IN = (0.42, 0.35, 0.30)
LIP_COL = (0.05, 0.04, 0.035)
WHISKER_COL = (0.70, 0.66, 0.60)
CLAW_COL = (0.18, 0.15, 0.13)

# Legs: (x, y, z) joints top -> elbow / knee -> wrist / hock -> foot; long leopard-like limbs.
FRONT = dict(joints=[(0.055, -0.175, 0.560), (0.105, -0.120, 0.330), (0.095, -0.165, 0.095), (0.093, -0.180, 0.055)],
             radii=[0.060, 0.052, 0.040, 0.033],
             muscles=[((0.080, -0.150, 0.470), (0.052, 0.095, 0.130)), ((0.103, -0.140, 0.240), (0.040, 0.045, 0.085))],
             heel=(0.0, 0.040), sole=0.050, ball_z=0.020, paw_r=0.034,
             paw=dict(toes=5, spread=1.7, toe_len=0.9, claw_len=0.75, flat=0.7))
HIND = dict(joints=[(0.070, 0.360, 0.560), (0.125, 0.265, 0.360), (0.115, 0.420, 0.140), (0.112, 0.400, 0.060)],
            radii=[0.070, 0.058, 0.040, 0.033],
            muscles=[((0.100, 0.330, 0.450), (0.075, 0.130, 0.140)), ((0.118, 0.330, 0.270), (0.042, 0.060, 0.085))],
            heel=(0.0, 0.045), sole=0.070, ball_z=0.020, paw_r=0.035,
            paw=dict(toes=5, spread=1.7, toe_len=0.9, claw_len=0.7, flat=0.7))
TAIL_PTS = [(0, 0.49, 0.545), (0, 0.56, 0.515), (0, 0.62, 0.465), (0, 0.67, 0.405), (0, 0.71, 0.345), (0, 0.735, 0.29),
            (0, 0.75, 0.245)]
TAIL_R = [0.045, 0.045, 0.043, 0.040, 0.035, 0.028, 0.012]


def extra_body(b):
    pass


def extra_details(mb, surf):
    pass


def shag_mask(co):
    return 1.0 if co.z > 0.2 else 0.3


def coat(co, n):
    co = Vector(co)
    d = co - Vector(HEAD_BASE)
    t, u, w = d.dot(HF) / HEAD_LEN, d.dot(HU) / HEAD_LEN, abs(d.x) / HEAD_LEN
    g = 0.5 + 0.5 * noise.noise(co * 25.0)
    if t > -0.15 and co.y < -0.25 and co.z > 0.42:                   # head: paler grizzled crown and cheeks, dark muzzle
        c = nh.lerp(COAT, GRIZ, nh.smoothstep(-0.25, 0.05, u) * (0.75 + 0.25 * g))
        er = math.hypot(t - EYE_T, u - EYE_U)
        c = nh.lerp(c, DARK, 0.8 * nh.smoothstep(0.16, 0.08, er))
        c = nh.lerp(c, DARK, 0.75 * nh.smoothstep(0.80, 0.95, t))
        c = nh.lerp(c, PALE, 0.7 * nh.smoothstep(-0.2, -0.32, u) * nh.smoothstep(0.2, 0.4, t))
        return c
    c = COAT
    c = nh.lerp(c, GRIZ, 0.85 * nh.smoothstep(0.1, 0.6, n.z) * nh.smoothstep(-0.05, -0.3, co.y) * (0.6 + 0.4 * g))   # pale nape
    c = nh.lerp(c, DARK, nh.smoothstep(0.36, 0.2, co.z))                                              # dark legs
    if co.y < -0.2:
        c = nh.lerp(c, PALE, 0.6 * nh.smoothstep(-0.2, -0.6, n.z) * nh.smoothstep(0.35, 0.45, co.z))  # throat
    if co.y > 0.5:
        c = nh.lerp(c, DARK, 0.5)
    return c


# ---------------------------------------------------------------- build

def legs(b, claws):
    """Caught mid-stride: left fore and right hind forward."""
    for sx, fs, hs in ((-1, -STRIDE, STRIDE * 0.8), (1, STRIDE * 0.8, -STRIDE)):
        J = [(p[0], p[1] + fs * k, p[2]) for p, k in zip(FRONT["joints"], (0, 0.4, 0.9, 1.0))]
        limb(b, J, FRONT["radii"], sx, [((c[0], c[1] + fs * 0.4, c[2]), r) for c, r in FRONT["muscles"]])
        heel = (J[-1][0], J[-1][1] + FRONT["heel"][0], FRONT["heel"][1])
        paw(b, claws, heel, (heel[0] + 0.005, heel[1] - FRONT["sole"], FRONT["ball_z"]), FRONT["paw_r"], sx,
            **FRONT["paw"])
        J = [(p[0], p[1] + hs * k, p[2]) for p, k in zip(HIND["joints"], (0, 0.3, 0.8, 1.0))]
        limb(b, J, HIND["radii"], sx, [((c[0], c[1] + hs * 0.4, c[2]), r) for c, r in HIND["muscles"]])
        heel = (J[-1][0], J[-1][1] + HIND["heel"][0], HIND["heel"][1])
        paw(b, claws, heel, (heel[0] + 0.005, heel[1] - HIND["sole"], HIND["ball_z"]), HIND["paw_r"], sx,
            **HIND["paw"])


def build():
    b = nh.MeshBuilder()
    claws = []
    b.add(body_loft(TRUNK), (1, 1, 1))
    b.add(_loft(lambda t, x, u: hp(t, x, u), SKULL, sides=30, steps=3), (1, 1, 1))
    if JAW:
        b.add(_loft(lambda t, x, u: hp(t, x, u), JAW, sides=22, steps=3), (1, 1, 1))
    for c, r in HEAD_LUMPS:     # (t, w, u) head-length units, radii in head lengths; mirrored when w != 0
        for sx in ((-1, 1) if c[1] else (1,)):
            b.add(nh.ellipsoid(tuple(hp(c[0], sx * c[1], c[2])), tuple(x * HEAD_LEN for x in r), subdivisions=3),
                  (1, 1, 1))
    legs(b, claws)
    b.add(nh.tube(TAIL_PTS, TAIL_R, sides=16), (1, 1, 1))
    extra_body(b)
    fused = fuse_shag(b, voxel=VOXEL, max_tris=MAX_TRIS, shag=SHAG, mask=shag_mask)
    paint(fused, coat)
    surf = Surf(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # eyes: dark, small, glossy, set into the head
    r = EYE_R * HEAD_LEN
    for sx in (-1, 1):
        p, n = surf.hit(hp(EYE_T, 0, EYE_U), (sx, 0, 0))
        n = (Vector(n) + HF * EYE_FWD).normalized()
        c = p - n * r * EYE_SINK
        mb.add(nh.ellipsoid(tuple(c), (r, r, r), subdivisions=3), EYE_COL)
        mb.add(nh.ellipsoid(tuple(c + n * r * 0.55), (r * 0.62,) * 3, subdivisions=2), (0.01, 0.01, 0.01))
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        mb.add(nh.ellipsoid(tuple(c + (n + up * 0.5 - HF * 0.2).normalized() * r * 0.95), (r * 0.14,) * 3,
                            subdivisions=1), (0.9, 0.9, 0.88))
    # nose pad (rhinarium) with nostrils
    p, _n = surf.hit(hp(0.8, 0, NOSE_U), HF)
    nr = NOSE_R * HEAD_LEN
    mb.add(nh.ellipsoid(tuple(p - HF * nr * 0.25), (nr * 1.25, nr * 0.75, nr), subdivisions=3,
                        deform=lambda v: 1.0 - 0.12 * max(0.0, v.z)), NOSE_COL)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(p + HF * nr * 0.35 + X * sx * nr * 0.55 - HU * nr * 0.1),
                            (nr * 0.35, nr * 0.22, nr * 0.25), subdivisions=1), (0.0, 0.0, 0.0))
    for sx in (-1, 1):
        o = hp(EAR_T, sx * EAR_W, EAR_U)
        q0, qn = surf.near(o)
        bm, inside = _ear(q0 - qn * EAR_H * HEAD_LEN * 0.08, (sx * EAR_TILT, 0.25, 1.0), (sx * 0.5, -1.0, 0.15),
                          EAR_H * HEAD_LEN, EAR_WID * HEAD_LEN, EAR_WID * HEAD_LEN * 0.35, EAR_WID * HEAD_LEN * 0.12)
        mb.add(bm, lambda co, n, f=inside: nh.lerp(EAR_OUT, EAR_IN, f(co, n)))
        # lip line
        pts = []
        for t in MOUTH_T:
            pp, nn = surf.near(hp(t, sx * 0.1, MOUTH_U(t)))
            pts.append(pp - nn * 0.0004)
        mb.add(nh.tube([tuple(x) for x in pts], [HEAD_LEN * k for k in (0.006, 0.009, 0.010, 0.009, 0.005)], sides=5),
               LIP_COL)
        for k in range(WHISKERS):
            root, nn = surf.near(hp(0.86 - 0.035 * k, sx * 0.1, -0.02 + 0.03 * k))
            d = Vector((sx * 1.0, 0.35 + 0.1 * k, -0.05 + 0.05 * k)).normalized()
            L = WHISKER_LEN * HEAD_LEN
            mb.add(nh.tube([tuple(root), tuple(root + d * L * 0.5 + Vector((0, L * 0.08, -L * 0.06))),
                            tuple(root + d * L + Vector((0, L * 0.25, -L * 0.2)))], [HEAD_LEN * 0.004, HEAD_LEN * 0.0025, 0.0],
                           sides=4), WHISKER_COL)
    for tip, d, r in claws:
        mb.add(nh.tube([tuple(tip - d * r * 0.25), tuple(tip + d * r * 0.4), tuple(tip + d * r * 0.8 + Vector((0, 0, -r * 0.15)))],
                       [r * 0.28, r * 0.2, 0.0], sides=6), CLAW_COL, alpha=nh.HORN_ALPHA)
    extra_details(mb, surf)
    belly, _n = surf.hit((0, 0.05, 0.0), (0, 0, 1))
    obj = finish(mb, NAME, REAL_HB)
    H = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly at {belly.z * REAL_HB:.4f}, height {H:.4f}, mapHip ~ {belly.z * REAL_HB / H:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
