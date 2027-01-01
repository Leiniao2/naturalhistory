"""
Procedural Procavia capensis (rock hyrax, dassie; Africa and the Middle East, Pliocene/Pleistocene
to today) for map colonies.

A rabbit-sized, tailless, rotund afrothere: head-body 40-58 cm, ~20-30 cm at the shoulder,
2.5-4.5 kg (Wikipedia; ADW; Olds & Shoshani 1982). Short legs with rubbery black soles, a hunched
back, a round rump with no visible tail, a short thick neck; a blunt, deep head with a rounded
crown, a short deep muzzle, full upper lips and a naked black rhinarium cleft into the upper lip,
large dark eyes set high with a pale spot above each, small round ears half hidden in the fur,
long black whiskers. Coat dense, grizzled grey-brown, paler buff below, with a dark (yellow-rimmed)
dorsal gland patch on the lower back.

Built with nh_neo_quad.py at a larger scale (only proportions matter in game); the head is lofted
here (as in ictitherium_viverrinum.py / pachycrocuta_brevirostris.py). Faces -Y, pivot on the
ground.

--rest: the lying-down pose (ProcaviaCapensisRest.fbx, species.json restModel) - nh_neo_quad.py's
generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism); this script's own
head/trunk (extra=extra) is placed through nh_neo_quad's own Layout, so it settles down with the
rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/procavia_capensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ProcaviaCapensis.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

# Head profile (fractions of head_len): t along the axis (0 = occiput, 1 = nose), top / bottom of
# the outline, half-width. Rock hyrax side and front photos: a rounded crown, broad round cheeks
# (the head nearly as wide as deep), a short deep muzzle, a blunt rounded front.
HEAD = [
    (-0.05, 0.15, -0.15, 0.17),
    (0.06, 0.30, -0.30, 0.30),
    (0.20, 0.36, -0.33, 0.36),
    (0.34, 0.35, -0.34, 0.37),
    (0.48, 0.30, -0.32, 0.31),
    (0.60, 0.245, -0.29, 0.25),
    (0.72, 0.205, -0.26, 0.21),
    (0.84, 0.175, -0.23, 0.18),
    (0.94, 0.145, -0.19, 0.15),
    (1.00, 0.105, -0.14, 0.115),
    (1.03, 0.05, -0.07, 0.06),
]


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units): brow over the eyes, zygomatic cheeks, masseters, upper lips,
    an eye socket in front of the brow."""
    side = abs(x)
    d = 0.0
    d += 0.018 * _g(t, 0.36, 0.06) * _g(z, 0.62, 0.20) * side           # brow over the big eye
    d += 0.040 * _g(t, 0.34, 0.12) * _g(z, -0.20, 0.40) * side          # round cheeks
    d += 0.030 * _g(t, 0.18, 0.10) * _g(z, -0.55, 0.30) * side          # jowls / masseter
    lipz = nh.smoothstep(0.62, 0.74, t) * (1 - nh.smoothstep(0.93, 1.03, t))
    d += 0.022 * lipz * _g(z, -0.40, 0.22) * side                       # full upper lips
    d -= 0.014 * lipz * _g(z, -0.85, 0.15) * side                       # small chin set in
    return d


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


def extra(b, L):
    """Lofted head, a full rounded trunk (chest, hunched back, round rump) and a thick short neck."""
    s = L.s
    sides = 32
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 6):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        narrow = 0.22 - 0.12 * nh.smoothstep(0.40, 0.70, t)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # broad, gently flat top of the skull and the muzzle bridge
                e = 2.0 / 2.5
                cx = math.copysign(abs(cx) ** e, cx)
                z = abs(z) ** e
            ww = w * (1.0 - narrow * max(0.0, -z))
            px, pz = cx * ww, mid + z * hh
            r = math.hypot(cx, z) or 1.0
            off = _head_offset(t, cx / r, z / r)
            ring.append(bm.verts.new(Vector(L.h(t, px + cx / r * off, pz + z / r * off))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    c = q.colour_of(s, q.COAT)
    b.add(bm, c)
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + 0.02, L.zf - gz * 0.05), (gy * 1.0, s.length * 0.40, gz * 1.08), subdivisions=3), c)   # full chest
    b.add(nh.ellipsoid((0, L.yh - 0.02, L.zh + gz * 0.05), (gy * 1.05, s.length * 0.42, gz * 1.10), subdivisions=3), c)  # round rump, no tail
    b.add(nh.ellipsoid((0, 0.0, L.zf + gz * 0.30), (gy * 0.95, s.length * 0.62, gz * 0.80), subdivisions=3), c)        # hunched back
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 + Vector((0, 0.02, -0.02))), tuple(n0.lerp(n1, 0.55)), tuple(n1 + Vector((0, 0.02, -0.01)))],
                  [s.neck_r[0] * 1.0, s.neck_r[0] * 0.9, s.neck_r[1] * 0.85], sides=16, scale_xy=(0.85, 1.05)), c)


def _rot(out, up=(0, 0, 1)):
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """A small, rounded ear set low at the back of the head and half hidden in the fur (rock hyrax
    photos), cupped forward. Crisp shell so it stays thin."""
    o = Vector(L.h(0.10, sx * 0.24, 0.18))
    base, n = surf.hit(o, (sx * 0.5, 0, 1.0))
    base = base - n * 0.008
    up = Vector((sx * 0.75, 0.35, 1.0)).normalized()
    face = Vector((sx * 0.55, -1.0, 0.10)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.050, 0.034
    rows, cols = 8, 8
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        k = max(0.0, (u - 0.35) / 0.65)
        w = W * (0.85 + 0.15 * min(1.0, u / 0.35)) * max(0.0, 1.0 - k * k) ** 0.5 + 0.002
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.012 * (1 - v * v) * (1 - u * 0.7)
            th = 0.004 + 0.006 * (1 - u)
            p = base + up * (u * H) + side * (v * w)
            rf.append(bm.verts.new(p - face * cup + face * th * 0.2))
            rb.append(bm.verts.new(p - face * cup - face * th))
        front.append(rf)
        back.append(rb)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]])
            bm.faces.new([back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]])
    for i in range(rows):
        for j in (0, cols):
            q4 = [front[i][j], back[i][j], back[i + 1][j], front[i + 1][j]]
            bm.faces.new(q4 if j == 0 else list(reversed(q4)))
    for j in range(cols):
        bm.faces.new([front[0][j], back[0][j], back[0][j + 1], front[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    inner, rim = (0.45, 0.36, 0.30), DARK

    def col(co, nrm):
        d = Vector(co) - base
        edge = max(abs(d.dot(side)) / max(W, 1e-6), d.dot(up) / H)
        if Vector(nrm).dot(face) > 0.3:
            return nh.lerp(inner, rim, nh.smoothstep(0.75, 0.98, edge))
        return nh.lerp(coat, rim, nh.smoothstep(0.65, 0.95, edge))
    mb.add(bm, col)


def _no_eye(*_a, **_k):
    """The builder's side bead eye is replaced by eyes() below."""


q.set_eye = _no_eye


def eyes(mb, L, surf):
    """Dark almond eyes set under the brow, looking forward-out, in a dark surround."""
    s = L.s
    r = s.eye_r
    for sx in (-1, 1):
        o = Vector(L.h(s.eye_t, 0, 0.16))
        d = (Vector((sx * 1.0, 0, 0)) + L.F * 0.30 + L.U * 0.30).normalized()
        pe, ne = surf.hit(o, d)
        long_ax = (L.F * 1.0 + L.U * 0.08)
        long_ax = (long_ax - ne * long_ax.dot(ne)).normalized()
        rot = Matrix((long_ax, ne.cross(long_ax).normalized(), ne)).transposed()
        mb.add(nh.ellipsoid(tuple(pe - ne * r * 0.15 + long_ax * r * 0.2), (r * 1.35, r * 1.10, r * 0.30),
                            subdivisions=2, rotation=rot), (0.07, 0.05, 0.04))
        centre = pe - ne * r * 0.78
        mb.add(nh.ellipsoid(tuple(centre), (r * 1.05,) * 3, subdivisions=3), (0.12, 0.07, 0.04))
        look = (ne * 0.9 + L.F * 0.3).normalized()
        mb.add(nh.ellipsoid(tuple(centre + look * r * 0.60), (r * 0.48,) * 3, subdivisions=2), (0.01, 0.01, 0.01))
        mb.add(nh.ellipsoid(tuple(centre + (look + L.U * 0.6).normalized() * r * 0.93), (r * 0.15,) * 3,
                            subdivisions=1), (0.95, 0.95, 0.92))


def nose(mb, L, surf):
    """Ears, eyes, a black rhinarium with comma nostrils at the muzzle tip."""
    s = L.s
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        ear(mb, L, surf, sx, coat)
    eyes(mb, L, surf)
    p, _n = surf.hit(L.h(0.8, 0, 0.0), L.F)
    c = p - L.F * 0.006
    # naked black rhinarium, split down the middle into the cleft upper lip
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(c + Vector((sx * 0.007, 0, 0))), (0.010, 0.009, 0.012), subdivisions=3, rotation=_rot(L.F, L.U)),
               (0.06, 0.05, 0.05))
        nos = c + L.F * 0.008 + Vector((sx * 0.009, 0, 0)) + L.U * 0.002
        mb.add(nh.ellipsoid(tuple(nos), (0.004, 0.003, 0.006), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.5, 0, 0)), L.U)), (0.01, 0.008, 0.008))
    for sx in (-1, 1):   # long dark whiskers from the muzzle sides
        for k in range(4):
            a = Vector(L.h(0.86, sx * 0.13, -0.04 + 0.03 * k))
            bv = a + Vector((sx * 0.13, -0.07 + 0.02 * k, -0.02 + 0.03 * k))
            mb.add(nh.tube([tuple(a), tuple(bv)], [0.0010, 0.0002], sides=3), (0.10, 0.09, 0.08))


def mouth(color=(0.05, 0.04, 0.03)):
    """Dark lip line along the muzzle to the gape below the eye."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.50 < t < 1.06:
            lip = -0.16 + 0.05 * nh.smoothstep(0.70, 0.50, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.025)
            if k > 0:
                return nh.lerp(c, color, k)
        return c
    return f


DARK = (0.16, 0.13, 0.11)


def hyrax_marks(pale_spot, gland, gland_rim, sole):
    """A pale spot above each eye, a dark muzzle, the dorsal gland patch on the lower back, and
    black soles."""
    def f(co, n, c, s):
        L = q.Layout(s)
        co = Vector(co)
        d = co - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if -0.2 < t < 1.1 and abs(co.x) < s.head_len * 0.5:
            if 0.33 < t < 0.45 and 0.21 < u < 0.31 and s.head_len * 0.13 < abs(co.x) < s.head_len * 0.30:
                c = nh.lerp(c, pale_spot, 0.8)                   # pale "eyebrow" spot
            elif t > 0.72:
                c = nh.lerp(c, DARK, 0.45)                       # darker muzzle
        gy = 0.10 * s.length
        r = math.hypot(co.x, co.y - gy)
        if n.z > 0.4 and r < s.length * 0.11:
            k = nh.smoothstep(s.length * 0.11, s.length * 0.07, r)
            c = nh.lerp(c, gland_rim, 0.7 * k)
            if r < s.length * 0.065:
                c = nh.lerp(c, gland, 0.85)
        if co.z < 0.03:
            c = nh.lerp(c, sole, 0.8)
        return c
    return f


SPEC = q.Spec(
    name="ProcaviaCapensisRest" if REST else "ProcaviaCapensis",
    rest=REST,
    leg_f=0.075, leg_h=0.07, length=0.56, girth=(0.21, 0.22), belly=1.1,
    leg_r=(0.060, 0.070), leg_taper=0.75, foot="paw", foot_r=1.1, stride=0.08,
    neck_len=0.05, neck_angle=14, neck_r=(0.17, 0.16),
    head_len=0.30, head_r=(0.06, 0.06), snout_r=(0.03, 0.03), head_pitch=8, cranium=0.8, jaw=0.6,
    eye_t=0.40, eye_u=0.5, eye_r=0.021,
    ears="none", tail_len=0.0,
    coat=(0.55, 0.47, 0.36), dark=(0.36, 0.30, 0.23), pale=(0.80, 0.72, 0.58), countershade=0.6,
    pattern=q.combine(hyrax_marks((0.80, 0.74, 0.62), (0.08, 0.06, 0.05), (0.62, 0.53, 0.36), (0.07, 0.06, 0.05)),
                      mouth()),
    extra=extra, extra_details=nose,
    shag=0.012, voxel=0.011, max_tris=3300,
)

if __name__ == "__main__":
    q.main(SPEC)
