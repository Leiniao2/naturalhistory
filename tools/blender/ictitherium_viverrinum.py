"""
Procedural Ictitherium viverrinum (Late Miocene, ~13-7 Ma, Eurasia; Pikermi, Samos, Baode) for
map colonies. A jackal- to civet-sized early hyaenid (~1.1-1.2 m with the tail, ~0.4-0.45 m at
the shoulder, ~15-25 kg) with a civet-like build: a long trunk on moderately long legs, digitigrade
four-toed feet, a long pointed but deep muzzle with cutting carnassials, broad cheekbones and a
bushy tail. Coat is inferred: tawny with faint dark stripes, pale cheeks and throat.

Built with nh_neo_quad.py; the head is lofted here (a jackal/civet-like skull profile with brow,
cheek and lip offsets, almond eyes, upright rounded-pointed ears and a black rhinarium), as in
pachycrocuta_brevirostris.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (IctitheriumViverrinumRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py and
pachycrocuta_brevirostris.py for the mechanism); this script's own head (extra=extra) is placed
through nh_neo_quad's own Layout, so it settles down with the rest of the body with no separate
change.

Usage:
  blender --background --python tools/blender/ictitherium_viverrinum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/IctitheriumViverrinum.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


# Head profile in head-axis units (fractions of head_len): t along the axis (0 = occiput, 1 = nose),
# top / bottom of the outline above / below the axis, half-width. A jackal / civet-like hyaenid
# skull (Ictitherium skulls, Pikermi: long but deep muzzle, broad zygomatic arches ~0.55 L)
# with soft tissue: domed crown, a shallow stop, a long tapering muzzle with a blunt front.
HEAD = [
    (-0.06, 0.13, -0.13, 0.14),
    (0.04, 0.25, -0.23, 0.24),
    (0.16, 0.30, -0.26, 0.285),
    (0.28, 0.29, -0.26, 0.30),
    (0.40, 0.25, -0.235, 0.25),
    (0.50, 0.195, -0.205, 0.18),
    (0.62, 0.160, -0.185, 0.145),
    (0.76, 0.135, -0.168, 0.122),
    (0.88, 0.118, -0.150, 0.106),
    (0.97, 0.104, -0.132, 0.094),
    (1.02, 0.078, -0.098, 0.072),
    (1.045, 0.036, -0.046, 0.036),
]


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units): brow over the eyes, zygomatic cheeks, masseters, upper lips,
    an eye socket in front of the brow."""
    side = abs(x)
    d = 0.0
    d += 0.022 * _g(t, 0.44, 0.05) * _g(z, 0.62, 0.20) * side
    d += 0.050 * _g(t, 0.30, 0.10) * _g(z, -0.15, 0.40) * side
    d += 0.025 * _g(t, 0.16, 0.08) * _g(z, -0.55, 0.30) * side
    lipz = nh.smoothstep(0.55, 0.68, t) * (1 - nh.smoothstep(0.92, 1.03, t))
    d += 0.018 * lipz * _g(z, -0.45, 0.20) * side
    d -= 0.012 * lipz * _g(z, -0.85, 0.15) * side
    d -= 0.012 * _g(t, 0.49, 0.04) * _g(z, 0.45, 0.16) * side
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
    """Lofted head, a deeper chest and a fuller neck."""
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
    b.add(nh.ellipsoid((0, L.ys + 0.04, L.zf - gz * 0.15), (gy * 0.95, s.length * 0.30, gz * 1.12), subdivisions=3), c)  # deep chest
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 + Vector((0, 0.02, -0.02))), tuple(n0.lerp(n1, 0.55)), tuple(n1 + Vector((0, 0.02, -0.01)))],
                  [s.neck_r[0] * 1.0, s.neck_r[0] * 0.9, s.neck_r[1] * 0.85], sides=16, scale_xy=(0.85, 1.05)), c)


def _rot(out, up=(0, 0, 1)):
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """An upright, broad-based ear with a rounded point (civet / jackal-like; inferred), cupped
    forward, pale inside, dark-rimmed. Crisp shell so it stays thin."""
    o = Vector(L.h(0.12, sx * 0.17, 0.16))
    base, n = surf.hit(o, (sx * 0.5, 0, 1.0))
    base = base - n * 0.008
    up = Vector((sx * 0.35, 0.15, 1.0)).normalized()
    face = Vector((sx * 0.35, -1.0, 0.05)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.058, 0.036
    rows, cols = 8, 8
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * (1.0 - u) ** 0.7 * (0.85 + 0.15 * (1 - u)) + 0.004 * (1 - u) + 0.002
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
    inner, rim = (0.80, 0.72, 0.60), DARK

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
        o = Vector(L.h(s.eye_t, 0, 0.14))
        d = (Vector((sx * 1.0, 0, 0)) + L.F * 0.45 + L.U * 0.25).normalized()
        pe, ne = surf.hit(o, d)
        long_ax = (L.F * 1.0 + L.U * 0.08)
        long_ax = (long_ax - ne * long_ax.dot(ne)).normalized()
        rot = Matrix((long_ax, ne.cross(long_ax).normalized(), ne)).transposed()
        mb.add(nh.ellipsoid(tuple(pe - ne * r * 0.15 + long_ax * r * 0.2), (r * 1.6, r * 0.95, r * 0.30),
                            subdivisions=2, rotation=rot), (0.07, 0.05, 0.04))
        centre = pe - ne * r * 0.78
        mb.add(nh.ellipsoid(tuple(centre), (r * 1.05,) * 3, subdivisions=3), (0.30, 0.18, 0.07))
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
    p, _n = surf.hit(L.h(0.8, 0, 0.03), L.F)
    c = p - L.F * 0.004
    mb.add(nh.ellipsoid(tuple(c), (0.018, 0.014, 0.015), subdivisions=3, rotation=_rot(L.F, L.U)), (0.05, 0.04, 0.04))
    for sx in (-1, 1):
        nos = c + L.F * 0.011 + Vector((sx * 0.007, 0, 0)) - L.U * 0.002
        mb.add(nh.ellipsoid(tuple(nos), (0.0045, 0.003, 0.0055), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.4, 0, 0)), L.U)), (0.01, 0.008, 0.008))


def mouth(color=(0.05, 0.04, 0.03)):
    """Dark lip line along the muzzle to the gape below the eye."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.45 < t < 1.06:
            lip = -0.11 + 0.04 * nh.smoothstep(0.62, 0.45, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.025)
            if k > 0:
                return nh.lerp(c, color, k)
        return c
    return f


DARK = (0.20, 0.15, 0.10)


def civet_spots(color, freq=10.0, amount=0.85):
    """Rows of dark blotches along the flanks and dark bars on the neck and shoulders (Bogdanov
    restoration; inferred from civets / striped hyena)."""
    from mathutils import noise as nz

    def f(co, n, c, s):
        L = q.Layout(s)
        co = Vector(co)
        if co.z < s.leg_f * 0.9 or co.y > L.yh + s.girth[1] * 0.5 or n.z < -0.4:
            return c
        if co.y < L.ys + 0.05:      # neck / shoulder bars
            k = 0.5 + 0.5 * math.sin((co.y * 1.0 - co.z * 0.5) * 14.0 * math.pi)
            return nh.lerp(c, color, amount * nh.smoothstep(0.6, 0.85, k))
        v = nz.noise(Vector((co.x * 2.0, co.y * freq, co.z * freq)))
        return nh.lerp(c, color, amount * nh.smoothstep(0.04, 0.16, v))
    return f


def tail_bands(color, freq=9.0, amount=0.8):
    """Dark rings round the bushy tail (Bogdanov restoration, inferred from civets)."""
    def f(co, n, c, s):
        L = q.Layout(s)
        if co.y < L.yh + s.girth[1] * 0.6:
            return c
        k = 0.5 + 0.5 * math.sin((co.y + co.z * 0.6) * freq * math.tau)
        return nh.lerp(c, color, amount * nh.smoothstep(0.55, 0.8, k))
    return f


def face_marks(dark, pale):
    """Civet/hyena-like face: pale cheeks, lips and throat, a darker muzzle top and eye patch."""
    def f(co, n, c, s):
        L = q.Layout(s)
        co = Vector(co)
        d = co - L.hb
        t = d.dot(L.F) / s.head_len
        up = d.dot(L.U) / s.head_len
        if -0.25 < t < 1.2 and (d - L.F * d.dot(L.F)).length < s.head_r[1] * 1.9:
            if up < -0.03:
                c = nh.lerp(c, pale, 0.75)                       # lips, chin, throat
            elif t > 0.45 and up > 0.0:
                c = nh.lerp(c, dark, 0.55)                       # muzzle top
            elif 0.2 < t < 0.45 and up > 0.0 and abs(co.x) > s.head_r[0] * 0.5:
                c = nh.lerp(c, dark, 0.35)                       # around the eyes
        return c
    return f


SPEC = q.Spec(
    name="IctitheriumViverrinumRest" if REST else "IctitheriumViverrinum",
    rest=REST,
    leg_f=0.27, leg_h=0.26, length=0.60, girth=(0.12, 0.15), belly=0.95,
    leg_r=(0.046, 0.05), leg_taper=0.58, foot="paw", foot_r=1.0, stride=0.12,
    neck_len=0.15, neck_angle=24, neck_r=(0.088, 0.078),
    head_len=0.25, head_r=(0.05, 0.05), snout_r=(0.025, 0.025), head_pitch=12, cranium=0.8, jaw=0.6,
    eye_t=0.47, eye_u=0.5, eye_r=0.013,
    ears="none",
    tail_len=0.60, tail_r=0.06, tail_droop=0.45, tail_tuft=0.0,
    coat=(0.55, 0.45, 0.31), dark=(0.30, 0.23, 0.15), pale=(0.80, 0.72, 0.58), countershade=0.5,
    pattern=q.combine(q.lower_legs((0.30, 0.22, 0.14), z1=0.55, amount=0.75), civet_spots((0.24, 0.18, 0.11)), tail_bands((0.22, 0.17, 0.11)),
                      face_marks((0.22, 0.17, 0.11), (0.82, 0.76, 0.64)), mouth()),
    extra=extra, extra_details=nose,
    shag=0.007, voxel=0.011, max_tris=3600,
)

if __name__ == "__main__":
    q.main(SPEC)
