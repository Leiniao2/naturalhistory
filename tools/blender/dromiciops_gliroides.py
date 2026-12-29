"""
Procedural Dromiciops gliroides (living, temperate rainforests of southern Chile and Argentina)
for map colonies: the monito del monte, a mouse-sized hibernating microbiotherian marsupial,
head and body 8-13 cm, tail 9-13 cm, 16-42 g (tools/dossiers/animals/dromiciops_gliroides.md).

Built like the photos, not like a rat: a plump, round-backed little body on short limbs with
pink grasping hands and feet (opposable hallux); a big rounded head about a third of head and
body, with a short tapering muzzle ending in a pink nose; very large dark eyes set forward on
the sides of the head inside black eye rings; thin, rounded, pinkish ears; a thick, furred,
slightly prehensile tail about as long as the body, swollen at the base (fat store). Coat
tawny-buff with a grey-brown saddle and whitish patches on the shoulders and hips, cream
throat and belly, an orange-tawny face.

Species-specific lofted build (sections measured on photos), self-contained in this script;
nh_neo_quad only lends its eye. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dromiciops_gliroides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DromiciopsGliroides.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import nh_model as nh  # noqa: E402
from nh_neo_quad import set_eye as _neo_eye  # noqa: E402

NAME = "DromiciopsGliroides"
REAL_HB = 0.11          # head and body, m
SMOOTH = 14
BACK_K = 0.18           # trunk sections a little narrower over the spine
EAR_ROUND = 3.0         # rounded ear outline

# Head frame (head-and-body lengths): occiput point, length, pitch down
HEAD_BASE = (0.0, -0.205, 0.335)
HEAD_LEN = 0.31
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

# Trunk (y, z top, z bottom, half width): plump, round-backed, highest over the loins.
TRUNK = [
    (-0.285, 0.330, 0.205, 0.110),
    (-0.215, 0.375, 0.150, 0.160),
    (-0.130, 0.410, 0.110, 0.195),
    (0.000, 0.455, 0.090, 0.215),
    (0.150, 0.480, 0.090, 0.220),
    (0.290, 0.465, 0.110, 0.205),
    (0.395, 0.420, 0.150, 0.175),
    (0.465, 0.355, 0.200, 0.120),
    (0.500, 0.300, 0.250, 0.040),
]

# Skull in head lengths: (t, top, bottom, half width, n, kt, kb). Broad rounded braincase and
# cheeks widest just behind the eye, short tapering muzzle.
SKULL = [
    (-0.06, 0.15, -0.14, 0.15, 2.0, 0.20, 0.20),
    (0.08, 0.28, -0.26, 0.29, 2.0, 0.25, 0.20),
    (0.24, 0.34, -0.29, 0.36, 2.0, 0.30, 0.25),
    (0.40, 0.31, -0.26, 0.34, 2.0, 0.30, 0.25),
    (0.55, 0.25, -0.21, 0.26, 2.1, 0.28, 0.20),
    (0.69, 0.18, -0.165, 0.185, 2.2, 0.25, 0.15),
    (0.81, 0.135, -0.13, 0.135, 2.2, 0.22, 0.10),
    (0.91, 0.105, -0.105, 0.10, 2.3, 0.15, 0.05),
    (0.975, 0.06, -0.07, 0.06, 2.2, 0.10, 0.00),
]
EYE_T, EYE_U, EYE_R = 0.57, 0.11, 0.108
EAR_T, EAR_W, EAR_U = 0.20, 0.25, 0.25

COAT = (0.62, 0.45, 0.28)       # tawny-buff
SADDLE = (0.34, 0.29, 0.25)     # grey-brown back
PATCH = (0.84, 0.79, 0.68)      # whitish shoulder and hip patches
CREAM = (0.90, 0.86, 0.76)      # throat and belly
FACE = (0.74, 0.50, 0.30)       # orange-tawny cheeks
RING = (0.05, 0.04, 0.035)      # eye rings
PINK = (0.86, 0.62, 0.58)       # nose, hands, feet
EAR_OUT = (0.60, 0.47, 0.42)
EAR_IN = (0.88, 0.70, 0.66)
TAIL = (0.44, 0.37, 0.31)
CLAW = (0.80, 0.72, 0.66)

FRONT = dict(joints=[(0.095, -0.125, 0.29), (0.150, -0.085, 0.150), (0.160, -0.150, 0.075), (0.165, -0.175, 0.030)],
             radii=[0.070, 0.050, 0.036, 0.030],
             muscles=[((0.115, -0.115, 0.22), (0.065, 0.085, 0.095))])
HIND = dict(joints=[(0.120, 0.320, 0.300), (0.170, 0.215, 0.170), (0.175, 0.330, 0.085), (0.170, 0.350, 0.030)],
            radii=[0.080, 0.058, 0.040, 0.032],
            muscles=[((0.125, 0.285, 0.240), (0.085, 0.125, 0.115))])


def body(b):
    b.add(body_loft(TRUNK), (1, 1, 1))
    b.add(_loft(lambda t, x, u: hp(t, x, u), SKULL, sides=28, steps=3), (1, 1, 1))
    # neck scruff joining the occiput to the shoulders
    b.add(nh.ellipsoid(tuple(hp(0.02, 0, 0.0) + Vector((0, 0.03, -0.01))), (0.13, 0.11, 0.12), subdivisions=3), (1, 1, 1))
    for sx in (-1, 1):
        # plump cheeks below and behind the eye
        b.add(nh.ellipsoid(tuple(hp(0.36, sx * 0.20, -0.12)), (0.06, 0.07, 0.055), subdivisions=3), (1, 1, 1))


def legs(b, claws):
    for sx, fs, hs in ((-1, -0.035, 0.030), (1, 0.030, -0.035)):
        J = [(p[0], p[1] + fs * k, p[2]) for p, k in zip(FRONT["joints"], (0, 0.4, 0.9, 1.0))]
        P = limb(b, J, FRONT["radii"], sx, FRONT["muscles"])
        heel = (J[-1][0], J[-1][1] + 0.005, 0.018)
        paw(b, claws, heel, (heel[0] + 0.01, heel[1] - 0.045, 0.014), 0.030, sx, toes=5, spread=2.0, toe_len=1.5,
            claw_len=0.35, flat=0.55)
        J = [(p[0], p[1] + hs * k, p[2]) for p, k in zip(HIND["joints"], (0, 0.3, 0.8, 1.0))]
        limb(b, J, HIND["radii"], sx, HIND["muscles"])
        heel = (J[-1][0], J[-1][1] + 0.02, 0.018)
        paw(b, claws, heel, (heel[0] + 0.005, heel[1] - 0.075, 0.014), 0.032, sx, toes=5, spread=2.0, toe_len=1.4,
            thumb=True, claw_len=0.35, flat=0.55)


def tail(b):
    pts = [(0, 0.47, 0.285), (0, 0.56, 0.255), (0, 0.65, 0.205), (0.005, 0.74, 0.150), (0.02, 0.83, 0.100),
           (0.05, 0.92, 0.065), (0.09, 1.00, 0.050), (0.14, 1.06, 0.055), (0.19, 1.10, 0.070)]
    rr = [0.068, 0.066, 0.058, 0.050, 0.043, 0.037, 0.031, 0.025, 0.012]
    b.add(nh.tube(pts, rr, sides=14), (1, 1, 1))


def coat(co, n):
    co = Vector(co)
    d = co - Vector(HEAD_BASE)
    t, u, w = d.dot(HF) / HEAD_LEN, d.dot(HU) / HEAD_LEN, abs(d.x) / HEAD_LEN
    if co.y > 0.49 and co.z < 0.30:                           # tail
        c = nh.lerp(TAIL, (0.32, 0.27, 0.23), nh.smoothstep(0.7, 1.05, co.y))
        return nh.lerp(c, (0.55, 0.47, 0.40), 0.4 * nh.smoothstep(-0.2, -0.8, n.z))
    if co.z < 0.07 and (abs(co.y + 0.16) < 0.12 or abs(co.y - 0.33) < 0.12):   # pink hands and feet
        return nh.lerp(COAT, PINK, nh.smoothstep(0.07, 0.045, co.z))
    if t > -0.1:                                              # head
        c = nh.lerp((0.46, 0.38, 0.31), FACE, nh.smoothstep(0.30, 0.0, u) * nh.smoothstep(0.15, 0.30, t))
        c = nh.lerp(c, CREAM, nh.smoothstep(-0.10, -0.22, u) * nh.smoothstep(0.1, 0.3, t))
        er = math.hypot((t - EYE_T) * (0.9 if t > EYE_T else 1.2), (u - EYE_U) * 1.15)
        c = nh.lerp(c, RING, 0.95 * nh.smoothstep(EYE_R * 1.6, EYE_R * 1.3, er) * nh.smoothstep(0.08, 0.14, w))
        c = nh.lerp(c, (0.62, 0.48, 0.40), nh.smoothstep(0.86, 0.97, t))   # sparse-haired muzzle tip
        return c
    # body: tawny base, grey-brown saddle, whitish shoulder and hip patches, cream belly
    c = COAT
    sad = nh.smoothstep(0.25, 0.65, n.z) * nh.smoothstep(-0.2, -0.05, co.y) * nh.smoothstep(0.48, 0.35, co.y)
    c = nh.lerp(c, SADDLE, 0.6 * sad * (0.7 + 0.3 * noise.noise(co * 18)))
    for py in (-0.13, 0.30):
        k = 1.0 - min(1.0, math.hypot((co.y - py) / 0.10, (co.z - 0.30) / 0.09))
        c = nh.lerp(c, PATCH, 0.8 * nh.smoothstep(0.0, 0.5, k) * nh.smoothstep(0.08, 0.14, abs(co.x)))
    c = nh.lerp(c, CREAM, nh.smoothstep(-0.05, -0.55, n.z) * nh.smoothstep(0.25, 0.15, co.z))
    if co.y < -0.18:
        c = nh.lerp(c, CREAM, nh.smoothstep(0.0, -0.5, n.z) * 0.9)
    return c


def build():
    b = nh.MeshBuilder()
    claws = []
    body(b)
    legs(b, claws)
    tail(b)
    fused = fuse_shag(b, voxel=0.0085, max_tris=6800, shag=0.004)
    paint(fused, coat)
    surf = Surf(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # very large, round, glossy black eyes, bulging a little, no lids showing (nocturnal)
    r = EYE_R * HEAD_LEN
    for sx in (-1, 1):
        p, n = surf.hit(hp(EYE_T, 0, EYE_U), (sx, 0, 0))
        n = (Vector(n) + HF * 0.55).normalized()
        c = p - n * r * 0.58
        mb.add(nh.ellipsoid(tuple(c), (r, r, r), subdivisions=3), (0.025, 0.02, 0.02))
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        mb.add(nh.ellipsoid(tuple(c + (n + up * 0.55 - HF * 0.2).normalized() * r * 0.93), (r * 0.16,) * 3, subdivisions=1),
               (0.92, 0.92, 0.90))
    # pink nose pad with nostrils at the muzzle tip
    p, _n = surf.hit(hp(0.8, 0, 0.0), HF)
    mb.add(nh.ellipsoid(tuple(p - HF * 0.004), (0.022, 0.016, 0.018), subdivisions=2), PINK)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(p + HF * 0.006 + X * sx * 0.009 - HU * 0.002), (0.006, 0.004, 0.005), subdivisions=1),
               (0.30, 0.15, 0.15))
        # thin, rounded, pinkish ears
        o = hp(EAR_T, sx * EAR_W, EAR_U)
        q0, qn = surf.near(o)
        bm, inside = _ear(q0 - qn * 0.004, (sx * 0.55, 0.30, 1.0), (sx * 0.55, -1.0, 0.1), 0.115, 0.066, 0.022, 0.006)
        mb.add(bm, lambda co, n, f=inside: nh.lerp(EAR_OUT, EAR_IN, f(co, n)))
        # mouth line and dark whiskers
        pts = []
        for t in (0.96, 0.90, 0.82, 0.74, 0.68):
            pp, nn = surf.near(hp(t, sx * 0.06, -0.06 - 0.02 * (0.96 - t)))
            pts.append(pp - nn * 0.0005)
        mb.add(nh.tube([tuple(x) for x in pts], [0.002, 0.0025, 0.0025, 0.002, 0.001], sides=5), (0.15, 0.08, 0.07))
        for k in range(4):
            root, nn = surf.near(hp(0.86 - 0.03 * k, sx * 0.08, -0.01 + 0.015 * k))
            d = (Vector((sx * 1.0, 0.25 + 0.1 * k, -0.05 + 0.06 * k))).normalized()
            mb.add(nh.tube([tuple(root), tuple(root + d * 0.06 + Vector((0, 0.01, -0.01))),
                            tuple(root + d * 0.12 + Vector((0, 0.03, -0.03)))], [0.0011, 0.0007, 0.0], sides=4),
                   (0.22, 0.19, 0.17))
    for tip, d, r in claws:
        mb.add(nh.tube([tuple(tip - d * r * 0.2), tuple(tip + d * r * 0.7)], [r * 0.30, 0.0], sides=6), CLAW,
               alpha=nh.HORN_ALPHA)
    belly, _n = surf.hit((0, 0.05, 0.0), (0, 0, 1))
    top = max(v.co.z for v in fused.verts) if False else None
    obj = finish(mb, NAME, REAL_HB)
    H = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly at {belly.z * REAL_HB:.4f}, height {H:.4f}, mapHip ~ {belly.z * REAL_HB / H:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
