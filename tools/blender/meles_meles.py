"""
Procedural the European badger (Meles meles, living, Europe and western Asia) for map colonies:
head and body 60-90 cm, tail 12-20 cm, shoulder ~30 cm, 7-17 kg (tools/dossiers/animals/meles_meles.md).

Built after side, front and three-quarter photos: a low, heavy wedge - a small, long, tapering head on
a thick neck widening into a broad body, widest and highest over the hips, carried on very short
legs, with long-haired flank fringes nearly brushing the ground; long digging claws on the
forefeet; a short, pale tail. Face: a long conical muzzle ending in a broad, mobile, pig-like black
nose pad; small dark eyes set in the black stripes; small, round ears with white tips. Coat:
grizzled silver-grey back and flanks, black legs, chest and belly; the white head with a broad
black stripe on each side from the muzzle through the eye and over the ear.

Species-specific lofted build, self-contained in this script. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/meles_meles.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MelesMeles.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "MelesMeles"
REAL_HB = 0.75          # head and body, m (shoulder ~0.3 m)
SMOOTH = 14
BACK_K = 0.15
EAR_ROUND = 2.8

# Head frame (head-and-body lengths): occiput point, length, pitch down
HEAD_BASE = (0.0, -0.295, 0.290)
HEAD_LEN = 0.215
HEAD_PITCH = 14.0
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

# Trunk (y, z top, z bottom, half width): a wedge - thick neck, shoulders 0.35, hips 0.41 and
# widest there (0.20); long flank fringes hang to ~0.07 above the ground.
TRUNK = [
    (-0.315, 0.315, 0.165, 0.085),
    (-0.255, 0.335, 0.120, 0.125),
    (-0.180, 0.350, 0.085, 0.160),
    (-0.080, 0.370, 0.070, 0.185),
    (0.060, 0.395, 0.068, 0.205),
    (0.200, 0.410, 0.072, 0.212),
    (0.320, 0.405, 0.090, 0.200),
    (0.415, 0.375, 0.130, 0.165),
    (0.470, 0.330, 0.190, 0.105),
    (0.500, 0.285, 0.235, 0.030),
]

# Head (head lengths): small braincase, long tapering conical muzzle, blunt broad nose pad.
SKULL = [
    (-0.06, 0.16, -0.16, 0.17, 2.0, 0.20, 0.20),
    (0.10, 0.27, -0.25, 0.30, 2.0, 0.30, 0.20),
    (0.26, 0.28, -0.26, 0.33, 2.0, 0.35, 0.25),
    (0.42, 0.23, -0.22, 0.27, 2.1, 0.35, 0.25),
    (0.56, 0.185, -0.185, 0.205, 2.2, 0.30, 0.15),
    (0.70, 0.150, -0.155, 0.160, 2.3, 0.25, 0.10),
    (0.84, 0.125, -0.130, 0.130, 2.4, 0.20, 0.10),
    (0.94, 0.110, -0.110, 0.115, 2.5, 0.15, 0.05),
    (1.0, 0.085, -0.085, 0.095, 2.4, 0.10, 0.00),
]
JAW = [
    (0.22, -0.08, -0.27, 0.24, 2.0, 0.10, 0.45),
    (0.45, -0.08, -0.23, 0.18, 2.1, 0.05, 0.40),
    (0.70, -0.09, -0.18, 0.12, 2.2, 0.00, 0.35),
    (0.86, -0.08, -0.15, 0.09, 2.2, 0.00, 0.30),
]
HEAD_LUMPS = [((0.25, 0.20, -0.08), (0.11, 0.14, 0.12)),     # cheek / masseter
              ((0.03, 0.0, 0.02), (0.18, 0.16, 0.18))]       # thick nape into the neck
EYE_T, EYE_U, EYE_R, EYE_FWD, EYE_SINK = 0.50, 0.11, 0.040, 0.45, 0.5
EYE_COL = (0.05, 0.03, 0.02)
NOSE_U, NOSE_R = 0.0, 0.085
EAR_T, EAR_W, EAR_U = 0.17, 0.27, 0.17
EAR_H, EAR_WID, EAR_TILT = 0.15, 0.14, 1.2
MOUTH_T = (0.95, 0.86, 0.76, 0.66, 0.56)
MOUTH_U = lambda t: -0.10 + 0.02 * nh.smoothstep(0.66, 0.56, t)   # noqa: E731
WHISKERS, WHISKER_LEN = 3, 0.20
VOXEL, MAX_TRIS, SHAG = 0.0075, 7600, 0.012
STRIDE = 0.04

GREY = (0.47, 0.44, 0.40)       # grizzled silver-grey
BLACK = (0.05, 0.05, 0.05)
WHITE = (0.90, 0.89, 0.85)
COAT, DARK = GREY, BLACK
NOSE_COL = (0.04, 0.035, 0.035)
EAR_OUT = (0.06, 0.06, 0.06)
EAR_IN = (0.85, 0.84, 0.80)
LIP_COL = (0.04, 0.035, 0.03)
WHISKER_COL = (0.70, 0.68, 0.64)
CLAW_COL = (0.58, 0.54, 0.48)   # long pale digging claws

FRONT = dict(joints=[(0.080, -0.180, 0.270), (0.130, -0.140, 0.150), (0.135, -0.175, 0.060), (0.135, -0.185, 0.040)],
             radii=[0.070, 0.058, 0.050, 0.046],
             muscles=[((0.100, -0.165, 0.230), (0.065, 0.095, 0.095)), ((0.133, -0.160, 0.110), (0.052, 0.052, 0.060))],
             heel=(0.010, 0.026), sole=0.075, ball_z=0.022, paw_r=0.044,
             paw=dict(toes=5, spread=1.7, toe_len=0.75, claw_len=0.95, flat=0.6))
HIND = dict(joints=[(0.090, 0.330, 0.330), (0.145, 0.250, 0.180), (0.140, 0.370, 0.070), (0.138, 0.380, 0.040)],
            radii=[0.085, 0.062, 0.052, 0.046],
            muscles=[((0.115, 0.310, 0.270), (0.085, 0.12, 0.11)), ((0.140, 0.315, 0.130), (0.052, 0.06, 0.060))],
            heel=(0.0, 0.026), sole=0.095, ball_z=0.022, paw_r=0.044,
            paw=dict(toes=5, spread=1.7, toe_len=0.75, claw_len=0.7, flat=0.6))
TAIL_PTS = [(0, 0.48, 0.30), (0.002, 0.538, 0.284), (0.008, 0.59, 0.252), (0.016, 0.628, 0.212), (0.022, 0.645, 0.182)]  # carried low, drooping
TAIL_R = [0.050, 0.055, 0.050, 0.038, 0.012]


def extra_body(b):
    # long-haired flank fringe (the "skirt") hanging low between the legs
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.165, 0.06, 0.13), (0.07, 0.24, 0.075), subdivisions=3), (1, 1, 1))


def ear_colour(co, n, inside, base):
    """Black ears with a white rim at the tip."""
    h = (Vector(co) - Vector(base)).z / (EAR_H * HEAD_LEN)
    return nh.lerp(EAR_OUT, EAR_IN, nh.smoothstep(0.35, 0.6, h))


def extra_details(mb, surf):
    pass


def shag_mask(co):
    return 1.0 if co.z > 0.09 else 0.4


def coat(co, n):
    co = Vector(co)
    d = co - Vector(HEAD_BASE)
    t, u, w = d.dot(HF) / HEAD_LEN, d.dot(HU) / HEAD_LEN, abs(d.x) / HEAD_LEN
    g = 0.5 + 0.5 * noise.noise(co * 30.0)
    if t > -0.05 and co.y < -0.28 and co.z > 0.14:                   # head: white with two black stripes
        c = WHITE
        # angle round the head axis: 0 on top, 90 on the side. White crown band, black stripe from
        # ~28 to ~82 degrees through the eye (eye ~60 degrees), white cheeks below; from just behind
        # the nose pad back over the ears.
        phi = math.degrees(math.atan2(w, max(u, -0.5) + 0.02))
        lo = 30.0 - 6.0 * nh.smoothstep(0.6, 0.2, t)
        hi = 78.0 + 10.0 * nh.smoothstep(0.6, 0.2, t)
        k = nh.smoothstep(lo - 5, lo + 2, phi) * nh.smoothstep(hi + 6, hi - 2, phi) * nh.smoothstep(0.96, 0.88, t)
        c = nh.lerp(c, BLACK, k)
        # dark throat and chin below the stripe towards the back
        c = nh.lerp(c, BLACK, 0.9 * nh.smoothstep(-0.12, -0.24, u) * nh.smoothstep(0.55, 0.30, t))
        return c
    c = nh.lerp(GREY, (0.42, 0.41, 0.39), 0.5 * g)
    c = nh.lerp(c, (0.78, 0.76, 0.72), 0.3 * max(0.0, noise.noise(co * 60.0)))     # silver guard-hair tips
    # black legs, chest and belly
    low = nh.smoothstep(0.20, 0.11, co.z) if co.y > -0.25 else nh.smoothstep(0.27, 0.19, co.z)
    c = nh.lerp(c, BLACK, max(low, nh.smoothstep(-0.2, -0.6, n.z)))
    if co.y > 0.47 and co.z > 0.18:
        c = nh.lerp(c, (0.78, 0.76, 0.70), 0.7)                                    # pale tail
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
        mb.add(bm, lambda co, n, f=inside, b0=q0: ear_colour(co, n, f, b0))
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
