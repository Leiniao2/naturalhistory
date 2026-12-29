"""
Procedural Cape fur seal (Arctocephalus pusillus, living, coasts of southern Africa and south-east
Australia) for map colonies, shown swimming (tools/dossiers/animals/arctocephalus_pusillus.md).

Strongly dimorphic: bulls 2.0-2.3 m and 200-360 kg with a massive neck and shoulders under a coarse
mane; cows 1.2-1.7 m and 40-110 kg, slim. The default build is the bull; --female builds the cow
(ArctocephalusPusillusFemale.fbx, species.json femaleModel) at her true size beside him.

Built after side, front and underwater photos: a fusiform body deepest at the chest, a thick neck,
a broad head with a pointed, slightly upturned muzzle, very large dark eyes, small rolled external
ears pointing back, long pale whiskers on full whisker pads, black nose with comma nostrils; long,
wing-like foreflippers (about a quarter of the body length, naked and black at the tips) swept back
and down in the stroke; hindflippers trailing back, widening to long cartilaginous toe flaps; a
tiny tail. Bull dark grey-brown, grizzled on the mane, paler on the muzzle; cow brownish grey above,
cream on the throat and chest. Flippers black-brown.

Species-specific lofted build, self-contained in this script. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/arctocephalus_pusillus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/ArctocephalusPusillus.fbx (ArctocephalusPusillusFemale.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import nh_model as nh  # noqa: E402

FEMALE = "--female" in sys.argv
NAME = "ArctocephalusPusillusFemale" if FEMALE else "ArctocephalusPusillus"
REAL_HB = 1.6 if FEMALE else 2.25      # nose to tail tip, m
SMOOTH = 12
BACK_K = 0.10
EAR_ROUND = 1.6

# Head frame (body lengths): occiput point, head length, pitch down
HEAD_BASE = (0.0, -0.335, 0.035) if not FEMALE else (0.0, -0.345, 0.025)
HEAD_LEN = 0.175 if not FEMALE else 0.165
HEAD_PITCH = 4.0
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




# ---------------------------------------------------------------- measurements (body length = 1)

if FEMALE:   # slim cow: thin neck, chest deepest just behind the foreflippers
    TRUNK = [
        (-0.355, 0.050, -0.040, 0.044),
        (-0.300, 0.062, -0.056, 0.058),
        (-0.200, 0.080, -0.078, 0.080),
        (-0.080, 0.090, -0.090, 0.090),
        (0.050, 0.085, -0.085, 0.088),
        (0.180, 0.073, -0.070, 0.074),
        (0.300, 0.055, -0.052, 0.055),
        (0.400, 0.038, -0.035, 0.038),
        (0.470, 0.025, -0.022, 0.025),
        (0.500, 0.016, -0.014, 0.014),
    ]
else:        # bull: massive neck and shoulders under the mane
    TRUNK = [
        (-0.345, 0.068, -0.055, 0.062),
        (-0.290, 0.092, -0.078, 0.088),
        (-0.200, 0.112, -0.102, 0.110),
        (-0.080, 0.115, -0.112, 0.116),
        (0.050, 0.102, -0.100, 0.106),
        (0.180, 0.084, -0.080, 0.086),
        (0.300, 0.060, -0.057, 0.062),
        (0.400, 0.040, -0.037, 0.041),
        (0.470, 0.026, -0.023, 0.026),
        (0.500, 0.017, -0.015, 0.015),
    ]

# Head in head lengths (t, top, bottom, half width, n, kt, kb): domed crown, eyes at the stop,
# a pointed muzzle with full whisker pads.
SKULL = [
    (-0.05, 0.28, -0.28, 0.30, 2.0, 0.20, 0.20),
    (0.10, 0.38, -0.36, 0.41, 2.0, 0.25, 0.20),
    (0.28, 0.40, -0.37, 0.43, 2.0, 0.30, 0.20),
    (0.45, 0.34, -0.31, 0.36, 2.0, 0.30, 0.20),
    (0.60, 0.24, -0.24, 0.25, 2.1, 0.25, 0.15),
    (0.74, 0.185, -0.20, 0.205, 2.2, 0.20, 0.10),
    (0.86, 0.135, -0.155, 0.150, 2.3, 0.15, 0.10),
    (0.95, 0.095, -0.11, 0.100, 2.3, 0.12, 0.05),
    (1.0, 0.055, -0.065, 0.06, 2.2, 0.10, 0.00),
]
EYE_T, EYE_U, EYE_R = 0.50, 0.16, 0.085
EAR_T, EAR_W, EAR_U = 0.20, 0.36, 0.17

if FEMALE:
    BACK = (0.36, 0.30, 0.24)
    BELLY = (0.60, 0.50, 0.38)
    THROAT = (0.72, 0.62, 0.48)
else:
    BACK = (0.20, 0.165, 0.135)
    BELLY = (0.30, 0.25, 0.20)
    THROAT = (0.34, 0.29, 0.23)
MANE = (0.36, 0.31, 0.25)
MUZZLE = (0.42, 0.36, 0.30)
FLIP = (0.09, 0.075, 0.065)
NOSE = (0.04, 0.035, 0.035)
WHISKER = (0.86, 0.83, 0.75)

FORE_ROOT = (0.068 if FEMALE else 0.085, -0.190, -0.050 if FEMALE else -0.055)
FORE_LEN = 0.26
HIND_ROOT = (0.030, 0.470, -0.010)
HIND_LEN = 0.20


def flipper(root, span_dir, chord_dir, length, chords, thicks, flat_n):
    """A flipper blade: airfoil sections (thick rounded leading edge, thin trailing edge) along the
    span; chords / thicks: half-chord and half-thickness at s = 0, 0.25, 0.5, 0.75, 1."""
    span_dir = Vector(span_dir).normalized()
    nrm = Vector(flat_n)
    chord_dir = (Vector(chord_dir) - span_dir * Vector(chord_dir).dot(span_dir)).normalized()
    nrm = (nrm - span_dir * nrm.dot(span_dir) - chord_dir * nrm.dot(chord_dir)).normalized()
    bm = bmesh.new()
    rings = []
    S, K = 12, 16
    for i in range(S + 1):
        s = i / S
        f = s * 4
        j = min(int(f), 3)
        fr = f - j
        a = chords[j] + (chords[j + 1] - chords[j]) * fr
        b = thicks[j] + (thicks[j + 1] - thicks[j]) * fr
        sweep = 0.25 * length * s * s       # tip swept back along the chord
        c = Vector(root) + span_dir * (length * s) + chord_dir * sweep
        ring = []
        for k in range(K):
            th = k / K * math.tau
            x = math.cos(th)                      # -1 leading edge .. +1 trailing edge
            yv = math.sin(th) * (0.55 + 0.45 * (1 - x) / 2) ** 1.2
            ring.append(bm.verts.new(c + chord_dir * (a * x) + nrm * (b * yv)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(K):
            j = (k + 1) % K
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    b = nh.MeshBuilder()
    b.add(body_loft(TRUNK, sides=32), (1, 1, 1))
    b.add(_loft(lambda t, x, u: hp(t, x, u), SKULL, sides=30, steps=3), (1, 1, 1))
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(hp(0.86, sx * 0.11, -0.06)), (0.085 * HEAD_LEN, 0.13 * HEAD_LEN, 0.085 * HEAD_LEN),
                           subdivisions=3), (1, 1, 1))                                   # whisker pads
        r = Vector((sx * FORE_ROOT[0], FORE_ROOT[1], FORE_ROOT[2]))
        b.add(nh.ellipsoid(tuple(r + Vector((sx * 0.01, 0.01, 0.01))), (0.045, 0.07, 0.045), subdivisions=3), (1, 1, 1))
        b.add(flipper(r, (sx * 0.80, 0.45, -0.40), (0, 1, 0), FORE_LEN, (0.050, 0.048, 0.042, 0.032, 0.014),
                      (0.020, 0.013, 0.009, 0.006, 0.003), (0, 0, 1)), (1, 1, 1))
        h = Vector((sx * HIND_ROOT[0], HIND_ROOT[1], HIND_ROOT[2]))
        b.add(flipper(h, (sx * 0.30, 1.0, -0.05), (sx * 1, 0, 0), HIND_LEN, (0.022, 0.028, 0.036, 0.044, 0.046),
                      (0.014, 0.009, 0.006, 0.004, 0.002), (0, 0, 1)), (1, 1, 1))
    fused = b.fuse(voxel=0.0055, smooth=SMOOTH, smooth_factor=0.6, max_tris=7600)
    fused.normal_update()
    paint(fused, coat)
    surf = Surf(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    r = EYE_R * HEAD_LEN
    for sx in (-1, 1):
        # large dark eye, glossy, set in a slightly darker rim
        p, n = surf.hit(hp(EYE_T, 0, EYE_U), (sx, 0, 0))
        n = (Vector(n) + HF * 0.45).normalized()
        c = p - n * r * 0.5
        mb.add(nh.ellipsoid(tuple(c), (r, r, r), subdivisions=3), (0.02, 0.015, 0.012))
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        mb.add(nh.ellipsoid(tuple(c + (n + up * 0.5 - HF * 0.2).normalized() * r * 0.95), (r * 0.15,) * 3,
                            subdivisions=1), (0.9, 0.9, 0.88))
        # small rolled ear pointing back
        q0, qn = surf.near(hp(EAR_T, sx * EAR_W, EAR_U))
        bm, _inside = _ear(q0 - qn * 0.002, (sx * 0.5, 0.9, 0.35), (sx * 0.9, -0.2, 0.2), 0.20 * HEAD_LEN,
                           0.045 * HEAD_LEN, 0.03 * HEAD_LEN, 0.02 * HEAD_LEN)
        mb.add(bm, BACK)
        # nostril
        p, n = surf.hit(hp(0.85, sx * 0.03, 0.0), HF)
        mb.add(nh.ellipsoid(tuple(p - HF * 0.002), (0.012 * 0.7, 0.006, 0.008), subdivisions=2), NOSE)
        # long pale whiskers fanning back from the pads
        for k in range(6):
            root, nn = surf.near(hp(0.90 - 0.035 * (k % 3), sx * 0.15, -0.02 - 0.05 * (k // 3) - 0.01 * (k % 3)))
            d = Vector((sx * 0.8, 0.55 + 0.08 * k, -0.15 - 0.05 * (k // 3))).normalized()
            L = (0.55 - 0.05 * (k % 3)) * HEAD_LEN
            mb.add(nh.tube([tuple(root), tuple(root + d * L * 0.5 + Vector((0, L * 0.05, -L * 0.06))),
                            tuple(root + d * L + Vector((0, L * 0.18, -L * 0.18)))],
                           [HEAD_LEN * 0.006, HEAD_LEN * 0.004, 0.0], sides=4), WHISKER)
    p, n = surf.hit(hp(0.8, 0, 0.0), HF)
    mb.add(nh.ellipsoid(tuple(p - HF * 0.003), (0.012, 0.007, 0.010), subdivisions=2), NOSE)
    bm = mb.bm
    bmesh.ops.scale(bm, vec=(REAL_HB,) * 3, verts=bm.verts)
    obj = mb.to_object(NAME)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    print(f"{NAME}: length {hi.y - lo.y:.2f} m, span {hi.x - lo.x:.2f} m")
    return obj


def coat(co, n):
    co = Vector(co)
    d = co - Vector(HEAD_BASE)
    t, u, w = d.dot(HF) / HEAD_LEN, d.dot(HU) / HEAD_LEN, abs(d.x) / HEAD_LEN
    g = 0.5 + 0.5 * noise.noise(co * 40.0)
    # flippers: anything well outside the trunk, or behind the body
    zt = 0.0
    for r0, r1 in zip(TRUNK, TRUNK[1:]):
        if r0[0] <= co.y <= r1[0]:
            k = (co.y - r0[0]) / (r1[0] - r0[0])
            zt = r0[3] + (r1[3] - r0[3]) * k
    if (co.y > -0.33 and abs(co.x) > zt + 0.035) or co.y > 0.5:
        return nh.lerp(FLIP, BACK, 0.25 * nh.smoothstep(0.03, 0.0, abs(co.x) - zt - 0.015)) if co.y <= 0.5 else FLIP
    c = nh.lerp(BELLY, BACK, nh.smoothstep(-0.5, 0.4, n.z))
    if co.y < -0.12:
        c = nh.lerp(c, THROAT, nh.smoothstep(-0.2, -0.7, n.z) * nh.smoothstep(-0.12, -0.25, co.y))
    if not FEMALE:     # grizzled mane over the neck and shoulders
        c = nh.lerp(c, MANE, 0.6 * nh.smoothstep(-0.10, -0.25, co.y) * nh.smoothstep(-0.1, 0.5, n.z) * g)
    if t > 0.55:
        c = nh.lerp(c, MUZZLE, 0.6 * nh.smoothstep(0.55, 0.8, t))
    return c


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.18, 0.24), views=((35, 22), (-90, 6), (20, 70)), size=640)
