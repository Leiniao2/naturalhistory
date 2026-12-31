"""
Procedural Pachycrocuta brevirostris (giant short-faced hyena, Pliocene to Middle Pleistocene,
~2.6-0.5 Ma, of Africa and Eurasia) for map colonies.

The largest true hyena: 90-100 cm at the shoulder, ~110 kg (large ones ~150 kg), a lioness-sized
Crocuta-plan animal (tools/dossiers/animals/pachycrocuta_brevirostris.md). Proportions follow
Mauricio Anton's skeletal diagram and life restoration and the Crocuta mounts: high, heavy
forequarters, a long well-muscled neck, a back sloping to a low rump, massive limbs with short
distal segments (fore longer than hind), and a very deep, domed skull with a high sagittal crest
and a short, broad, blunt muzzle (brevirostris). Coat (restoration, inferred): tawny, paler below,
dark transverse bars on the flanks, dark spots on the legs, dark muzzle, dark crest along the neck
and a bushy dark-tipped tail. Head and body geometry adapted from dinocrocuta_gigantea.py; the face (lofted head with brow,
cheek and lip offsets, cupped round ears, forward-out almond eyes, big rhinarium) follows its hyena
face with the muzzle shortened for brevirostris.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (PachycrocutaBrevirostrisRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).

Usage:
  blender --background --python tools/blender/pachycrocuta_brevirostris.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/PachycrocutaBrevirostris.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# Muzzle shortening (brevirostris): head-axis positions ahead of the stop (t 0.47) are pulled back
# by MZ, from the Musee Crozatier and Zhoukoudian skulls (snout clearly shorter than Crocuta's and
# Dinocrocuta's, the face very deep under a towering sagittal crest).
MZ = 0.76   # b18 re-audit: 0.85 -> 0.76 (side head photos: muzzle ahead of the eye ~0.45 of head length)


def _m(t):
    return t if t <= 0.47 else 0.47 + (t - 0.47) * MZ


# Head profile in head-axis units (fractions of head_len): t along the axis (0 = occiput, 1 = nose),
# top / bottom height of the outline above / below the axis, and half-width. Taken from the hyena
# head of dinocrocuta_gigantea.py (D. gigantea skulls) with the soft face of the spotted hyena
# (front and profile photos): a high crown over the sagittal crest and temporal muscles, the forehead
# arched into a dome that runs in an almost straight, gently falling line onto a short, deep,
# straight-topped muzzle with a blunt, near-vertical front; very broad cheeks (zygomatic breadth
# ~0.65 L) over massive jaw muscles; muzzle ~0.5 of cheek width from the front.
HEAD = [
    (-0.08, 0.16, -0.15, 0.16),
    (0.05, 0.33, -0.27, 0.27),
    (0.20, 0.405, -0.335, 0.34),
    (0.34, 0.375, -0.34, 0.355),
    (0.47, 0.32, -0.32, 0.285),
    (0.59, 0.265, -0.30, 0.22),
    (0.72, 0.226, -0.278, 0.187),
    (0.86, 0.202, -0.252, 0.166),
    (0.95, 0.190, -0.245, 0.156),
    (1.00, 0.176, -0.232, 0.146),
    (1.035, 0.160, -0.205, 0.132),
    (1.055, 0.106, -0.125, 0.094),
]
# b18 re-audit: the muzzle widened toward the hyena front face (muzzle ~0.55 of cheek width, broad blunt nose)
HEAD = [(_m(t), top, bot, w * (1.0 + 0.2 * nh.smoothstep(0.45, 0.7, t))) for t, top, bot, w in HEAD]


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units) for the soft features the voxel fuse keeps: brow ridges over the eyes,
    the broad zygomatic cheeks and the bone-cracker's huge masseters (the face widest below and behind
    the eyes, as in hyena front photos), the lips along the muzzle and a shallow socket for the eye."""
    side = abs(x)
    d = 0.0
    d += 0.034 * _g(t, 0.45, 0.055) * _g(z, 0.68, 0.20) * side          # brow ridge
    d += 0.095 * _g(t, 0.36, 0.11) * _g(z, -0.22, 0.40) * side          # cheek / zygomatic arch
    d += 0.040 * _g(t, 0.20, 0.09) * _g(z, -0.55, 0.32) * side          # masseter
    lipz = nh.smoothstep(_m(0.52), _m(0.66), t) * (1 - nh.smoothstep(_m(0.88), _m(1.02), t))
    d += 0.034 * lipz * _g(z, -0.40, 0.20) * side                       # hanging upper lips
    d -= 0.020 * lipz * _g(z, -0.80, 0.16) * side                       # chin set in under the lips
    d -= 0.016 * _g(t, 0.51, 0.04) * _g(z, 0.52, 0.16) * side           # eye socket in front of the brow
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
    """Lofted bone-cracker head, heavy forequarters and withers."""
    s = L.s
    sides = 36
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 6):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        narrow = 0.24 - 0.16 * nh.smoothstep(0.40, 0.70, t)   # jaw narrower under the cheeks, less under the muzzle
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # flatter, broad top over the forehead and the muzzle bridge (superellipse)
                e = 2.0 / (3.0 - 0.5 * nh.smoothstep(0.45, 0.65, t))
                cx = math.copysign(abs(cx) ** e, cx)
                z = abs(z) ** e
            elif t > 0.55:   # squarer chin and lower lips under the blunt muzzle
                e = 2.0 / 2.6
                cx = math.copysign(abs(cx) ** e, cx)
                z = -(abs(z) ** e)
            ww = w * (1.0 - narrow * max(0.0, -z))
            ww *= 1.0 - 0.18 * nh.smoothstep(0.52, 0.70, t) * max(0.0, z)   # bridge a little narrower than the lips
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
    # deep chest and high, heavy withers: the hyena-like forequarter that makes the back slope down
    b.add(nh.ellipsoid((0, L.ys + 0.06, L.zf - gz * 0.10), (gy * 0.98, s.length * 0.36, gz * 1.22), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.ys + s.length * 0.14, L.zf + gz * 0.40), (gy * 0.82, s.length * 0.62, gz * 0.85), subdivisions=3), c)
    for sx in (-1, 1):   # shoulder / triceps mass
        b.add(nh.ellipsoid((sx * gy * 0.50, L.ys + 0.02, L.zf + gz * 0.05), (gy * 0.50, 0.15, gz * 0.95),
                           subdivisions=3), c)
    # tucked-up loins: a narrower, shallower waist in front of the rump
    b.add(nh.ellipsoid((0, L.yh - 0.04, L.zh + gz * 0.22), (gy * 0.85, s.length * 0.26, gz * 0.72), subdivisions=3), c)
    # thick neck, deeper below (throat) than the builder tube
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 + Vector((0, 0.02, -0.02))), tuple(n0.lerp(n1, 0.55)), tuple(n1 + Vector((0, 0.03, -0.01)))],
                  [s.neck_r[0] * 1.05, s.neck_r[0] * 0.92, s.neck_r[1] * 1.0], sides=16, scale_xy=(0.88, 1.08)), c)
    # robust forearms: taper from elbow to wrist
    r = s.leg_r[0]
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        elbow = Vector((x, L.ys + r * 0.6, s.leg_f * 0.88))
        wrist = Vector((x, L.ys + st * 0.55, s.leg_f * 0.36))
        b.add(nh.tube([tuple(elbow + Vector((0, 0, r * 0.8))), tuple(elbow.lerp(wrist, 0.45)), tuple(wrist)],
                      [r * 1.3, r * 1.1, r * 0.78], sides=12, scale_xy=(0.9, 1.1)), c)
    # short bushy tail hanging down behind, the brush darker (restoration)
    root = Vector((0, L.yh + gy * 0.75, L.zh + gz * 0.45))
    pts, rr = [root], [0.045]
    d = Vector((0, 1, -0.15)).normalized()
    for i in range(5):   # hangs down off the rump like a hyena's, brush swinging a little aside
        d = (d + Vector((0.04 * i, 0, -0.55))).normalized()
        pts.append(pts[-1] + d * 0.075)
    rr += [0.05, 0.065, 0.075, 0.07, 0.035]
    b.add(nh.tube([tuple(p) for p in pts[:3]], rr[:3], sides=10), c)
    b.add(nh.tube([tuple(p) for p in pts[2:]], rr[2:], sides=10), q.colour_of(s, q.MANE))


def crest(color):
    """A short darker crest of hair along the top of the neck and withers."""
    def f(co, n, c, s):
        L = q.Layout(s)
        if n.z < 0.55 or abs(co.x) > 0.06:
            return c
        if not (L.head0.y + 0.05 < co.y < L.ys + s.length * 0.45):
            return c
        return nh.lerp(c, color, 0.65 * (1 - abs(co.x) / 0.06))
    return f


def flank_stripes(color, freq=15.0, amount=0.9):
    """Dark transverse stripes over the flanks, rump and upper legs (restoration)."""
    def f(co, n, c, s):
        L = q.Layout(s)
        if co.y < L.ys - 0.05 or co.y > L.yh + 0.12 or co.z < s.leg_h * 0.95 or n.z < -0.30:
            return c
        band = 0.5 + 0.5 * math.sin(co.y * freq * math.tau / 2 + 0.55 * co.z * freq + 0.8 * nh_noise(co))
        return nh.lerp(c, color, amount * nh.smoothstep(0.74, 0.88, band))
    return f


def leg_bars(color, amount=0.6):
    def f(co, n, c, s):
        if not (0.08 < co.z < s.leg_f * 0.9) or abs(co.x) < s.girth[0] * 0.3:
            return c
        band = 0.5 + 0.5 * math.sin(co.z * 22 * math.tau / 2 + co.y * 2.0)
        return nh.lerp(c, color, amount * nh.smoothstep(0.72, 0.9, band))
    return f


def nh_noise(co):
    import mathutils.noise as noise
    return noise.noise(Vector(co) * 4.0)


def mouth(color=(0.03, 0.025, 0.02)):
    """Dark lip line along the muzzle, curving up at the corner of the mouth."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        x = abs(d.x) / s.head_len
        if 0.45 < t < _m(1.07):
            # the lip line runs round the front under the nose (a shallow arch seen head-on) and
            # back along the sides to the gape below the eye
            lip = -0.135 + 0.06 * nh.smoothstep(0.62, 0.45, t) + 0.03 * (1 - nh.smoothstep(0.0, 0.10, x)) * nh.smoothstep(_m(0.95), _m(1.02), t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.036)
            if t > _m(0.99) and x < 0.010 and -0.10 < u < 0.04:   # philtrum under the nose
                k = max(k, 0.8)
            if k > 0:
                return nh.lerp(c, color, k)
        return c
    return f


def _rot(out, up=(0, 0, 1)):
    """A rotation whose local z points along `out` and local y as close to `up` as possible."""
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """A big, rounded, cupped hyena ear (Crocuta photos; inferred for Dinocrocuta): a thin shell,
    broad and round-topped, set high and wide on the crown, standing up and out with the opening
    forward, pale inside with a dark rim. Crisp (not voxel-fused) so it stays thin."""
    o = Vector(L.h(0.13, sx * 0.20, 0.15))
    base, n = surf.hit(o, (sx * 0.6, 0, 1.0))
    base = base - n * 0.014
    up = Vector((sx * 0.55, 0.10, 1.0)).normalized()          # leaning out ~30 deg and slightly back
    face = Vector((sx * 0.45, -1.0, 0.05)).normalized()        # the opening looks forward-out
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.125, 0.058                                        # ear height, half-width at the widest
    rows, cols = 8, 9
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        # broad, round-topped: full width up to ~half height, then a semicircular top
        k = max(0.0, (u - 0.45) / 0.55)
        w = W * (0.82 + 0.18 * min(1.0, u / 0.45)) * max(0.0, 1.0 - k * k) ** 0.5
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.024 * (1 - v * v) * (1 - u * 0.6)        # hollow in front
            th = 0.006 + 0.010 * (1 - u)
            p = base + up * (u * H) + side * (v * w)
            rf.append(bm.verts.new(p - face * cup + face * th * 0.2))
            rb.append(bm.verts.new(p - face * cup - face * th))
        front.append(rf)
        back.append(rb)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]])
            bm.faces.new([back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]])
    for i in range(rows):   # rims
        for j in (0, cols):
            q4 = [front[i][j], back[i][j], back[i + 1][j], front[i + 1][j]]
            bm.faces.new(q4 if j == 0 else list(reversed(q4)))
    for j in range(cols):
        bm.faces.new([front[rows][j], front[rows][j + 1], back[rows][j + 1], back[rows][j]])
        bm.faces.new([front[0][j], back[0][j], back[0][j + 1], front[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    inner = (0.78, 0.68, 0.55)
    rim = DARK

    def col(co, nrm):
        d = Vector(co) - base
        edge = max(abs(d.dot(side)) / W, d.dot(up) / H)
        if Vector(nrm).dot(face) > 0.3:
            return nh.lerp(inner, rim, nh.smoothstep(0.70, 0.95, edge))
        return nh.lerp(coat, rim, nh.smoothstep(0.55, 0.90, edge))
    mb.add(bm, col)


_builder_set_eye = q.set_eye


def _no_eye(*_a, **_k):
    """The builder's side-facing bead eye is replaced by eyes() below (hyena eyes look forward-out)."""


q.set_eye = _no_eye


def eyes(mb, L, surf):
    """Dark, almond eyes set under the brow at the corner between forehead and cheek, looking
    forward-out as in hyena front photos, in a dark almond surround."""
    s = L.s
    r = s.eye_r
    for sx in (-1, 1):
        o = Vector(L.h(s.eye_t, 0, 0.17))
        d = (Vector((sx * 1.0, 0, 0)) + L.F * 0.55 + L.U * 0.25).normalized()
        pe, ne = surf.hit(o, d)
        long_ax = (L.F * 1.0 + L.U * 0.05)
        long_ax = (long_ax - ne * long_ax.dot(ne)).normalized()
        rot = Matrix((long_ax, ne.cross(long_ax).normalized(), ne)).transposed()
        mb.add(nh.ellipsoid(tuple(pe - ne * r * 0.15 + long_ax * r * 0.2), (r * 1.35, r * 0.8, r * 0.30),
                            subdivisions=2, rotation=rot), (0.07, 0.05, 0.04))
        centre = pe - ne * r * 0.78
        mb.add(nh.ellipsoid(tuple(centre), (r * 1.05,) * 3, subdivisions=3), (0.20, 0.12, 0.06))
        look = (ne * 0.9 + L.F * 0.3).normalized()
        mb.add(nh.ellipsoid(tuple(centre + look * r * 0.60), (r * 0.48,) * 3, subdivisions=2), (0.01, 0.01, 0.01))
        mb.add(nh.ellipsoid(tuple(centre + (look + L.U * 0.6).normalized() * r * 0.93), (r * 0.15,) * 3,
                            subdivisions=1), (0.95, 0.95, 0.92))


def nose_and_canines(mb, L, surf):
    s = L.s
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        ear(mb, L, surf, sx, coat)
    eyes(mb, L, surf)
    # a big, blunt black rhinarium at the top of the muzzle front, overhanging the lip, comma nostrils
    p, _n = surf.hit(L.h(0.8, 0, 0.09), L.F)
    nose = (0.06, 0.05, 0.05)
    c = p - L.F * 0.017   # set deeper into the short muzzle (b18: 0.010 -> 0.017, flush rhinarium)
    mb.add(nh.ellipsoid(tuple(c), (0.034, 0.027, 0.026), subdivisions=3, rotation=_rot(L.F, L.U)), nose)
    for sx in (-1, 1):
        nos = c + L.F * 0.020 + Vector((sx * 0.012, 0, 0)) - L.U * 0.002
        mb.add(nh.ellipsoid(tuple(nos), (0.007, 0.005, 0.009), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.4, 0, 0)), L.U)), (0.01, 0.008, 0.008))
    for sx in (-1, 1):   # upper canines, the lower half showing below the lip
        o = Vector(L.h(_m(0.90), sx * 0.10, -0.05))
        lip, _n = surf.hit(o, (0, 0, -1))
        root = lip + Vector((0, 0, 0.02))
        mb.add(q.bent_tube(root, (0, -0.12, -1), 0.046, 0.013, tip_r=0.003, bend=(0, 0.25, 0)),
               nh.horn_gradient(root, root + Vector((0, 0, -0.055)), (0.80, 0.76, 0.64), (0.93, 0.91, 0.85)),
               alpha=nh.IVORY_ALPHA)


DARK = (0.20, 0.14, 0.10)


def underside(color, amount=0.75):
    """Pale greyish belly, throat and inner legs (restoration)."""
    def f(co, n, c, s):
        k = nh.smoothstep(-0.05, -0.6, n.z)
        if co.z < s.leg_f * 0.9 and abs(co.x) < s.girth[0] * 0.75:
            k = max(k, 0.6 * nh.smoothstep(0.3, -0.3, n.x * (1 if co.x > 0 else -1)))
        L = q.Layout(s)   # the head stays dark-faced: only the throat under the jaw is pale (Crocuta photos)
        th = (Vector(co) - L.hb).dot(L.F) / s.head_len
        k *= 1.0 - 0.85 * nh.smoothstep(0.05, 0.30, th)
        return nh.lerp(c, color, amount * k)
    return f


def leg_spots(color, amount=0.85):
    """Dark spots on the lower legs (restoration), not bars."""
    sp = q.spots(color, freq=9.0, size=0.30, amount=amount, zmin=0.05)

    def f(co, n, c, s):
        if not (0.06 < co.z < s.leg_f * 0.85) or abs(co.x) < s.girth[0] * 0.3:
            return c
        return sp(co, n, c, s)
    return f


REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="PachycrocutaBrevirostrisRest" if REST else "PachycrocutaBrevirostris",
    rest=REST,
    leg_f=0.50, leg_h=0.38, length=0.74, girth=(0.19, 0.235), belly=0.95,
    leg_r=(0.082, 0.068), leg_taper=0.62, foot="paw", foot_r=1.15, stride=0.12,
    neck_len=0.30, neck_angle=14, neck_r=(0.22, 0.16),
    head_len=0.36, head_r=(0.09, 0.10), snout_r=(0.04, 0.045), head_pitch=18, cranium=1.0, jaw=0.7,
    eye_t=0.47, eye_u=0.8, eye_r=0.021,
    ears="none",
    tail_len=0.0, mane=0.05,
    coat=(0.70, 0.53, 0.32), dark=(0.45, 0.34, 0.22), pale=(0.84, 0.78, 0.66), mane_col=DARK,
    pattern=q.combine(underside((0.80, 0.77, 0.70)), flank_stripes(DARK, freq=14.0, amount=0.9), leg_spots(DARK), crest(DARK),
                      q.face((0.17, 0.13, 0.10), t0=0.50, amount=0.72), mouth()),
    extra=extra, extra_details=nose_and_canines,
    shag=0.005, voxel=0.016, max_tris=6200,
)

if __name__ == "__main__":
    q.main(SPEC)
