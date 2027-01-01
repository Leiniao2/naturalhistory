"""
Procedural Amphicyon ingens (Middle Miocene, Barstovian, of North America) for map colonies:
a giant "bear-dog" of about 550 kg.

Proportions from the AMNH mounted skeleton (lateral and three-quarter photos) and the
Roman Uchytel restoration (tools/dossiers/animals/amphicyon_ingens.md): a very large, deep,
wolf-like skull (about a quarter of head-body length) with a high sagittal crest and big
canines; a short, thick bear-like neck; a deep chest on long, heavy semi-plantigrade limbs
with the forelimbs the stoutest; a long, thick tail about 0.4 of head-body. Grey-brown coat
(inferred) with a darker muzzle. Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (AmphicyonIngensRest.fbx, species.json restModel) - nh_neo_quad.py's
generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism); this script's own
head/shoulders (extra=head) are placed through nh_neo_quad's own Layout, so they settle down with
the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/amphicyon_ingens.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AmphicyonIngens.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


# Head profile in head-axis units (fractions of head_len): t along the axis (0 = occiput, 1 = nose),
# top / bottom height of the outline above / below the axis, and half-width. Measured on the
# A. major skull (MNHN: orbit at ~0.46 of skull length from the front, zygomatic breadth ~0.57 L),
# the AMNH A. ingens mount and the Uchytel / Siliceo restorations, with the soft face of the wolf and
# the brown bear (front-face photos): a high crown over the temporal muscles, a forehead that drops in
# a clear stop in front of the eyes onto a long, straight-topped, deep muzzle; the face is widest over
# the cheeks just below and behind the eyes (a broad wedge from the front, muzzle ~0.42 of cheek width).
HEAD = [
    (-0.08, 0.17, -0.15, 0.15),
    (0.05, 0.27, -0.25, 0.23),
    (0.20, 0.315, -0.30, 0.325),   # broad zygomatic arches (A. major skull), so the face is a wedge head-on
    (0.34, 0.30, -0.295, 0.345),
    (0.46, 0.25, -0.27, 0.265),
    (0.56, 0.192, -0.245, 0.185),
    (0.68, 0.18, -0.27, 0.18),
    (0.84, 0.165, -0.25, 0.158),   # deep, broad muzzle and jaw (Uchytel restoration; huge canines)
    (0.93, 0.155, -0.22, 0.142),
    (0.99, 0.145, -0.17, 0.118),
    (1.035, 0.118, -0.06, 0.072),
]


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units) for the soft features the voxel fuse keeps: brow ridges over the eyes,
    zygomatic cheeks and masseter jowls (widest below the eye line, as in wolf and bear faces) and the
    hanging upper lips along the muzzle."""
    side = abs(x)
    d = 0.0
    d += 0.036 * _g(t, 0.44, 0.055) * _g(z, 0.70, 0.20) * side          # brow ridge
    d += 0.080 * _g(t, 0.39, 0.09) * _g(z, -0.32, 0.36) * side         # cheek / zygomatic arch
    d += 0.022 * _g(t, 0.20, 0.08) * _g(z, -0.55, 0.30) * side          # masseter
    d += 0.022 * nh.smoothstep(0.50, 0.66, t) * (1 - nh.smoothstep(0.92, 1.02, t)) * _g(z, -0.38, 0.22) * side  # lips
    d -= 0.014 * _g(t, 0.50, 0.035) * _g(z, 0.55, 0.16) * side         # eye socket in front of the brow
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


def head(b, L):
    """A lofted wolf-like head with egg-shaped cross-sections (wider over the cheeks, narrowing
    into the jaw) replacing the builder's ellipsoid head, which read as a pig or hippo."""
    s = L.s
    HL = s.head_len
    sides = 36
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 6):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        # jaw narrowing under the cranium, little under the lipped muzzle
        narrow = 0.30 - 0.22 * nh.smoothstep(0.40, 0.70, t)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # flatter top (superellipse) over forehead and muzzle bridge
                e = 2.0 / (3.1 - 0.6 * nh.smoothstep(0.40, 0.60, t))   # broad flat forehead, rounder bridge
                cx = math.copysign(abs(cx) ** e, cx)
                z = abs(z) ** e
            ww = w * (1.0 - narrow * max(0.0, -z))
            # the muzzle is a wedge from the front: a narrow bridge over flaring upper lips
            ww *= 1.0 - 0.30 * nh.smoothstep(0.50, 0.68, t) * max(0.0, z)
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
    # deep chest and broad shoulders tapering to a narrower waist (the builder trunk is a straight tube)
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + 0.10, L.zf - gz * 0.12), (gy * 1.12, s.length * 0.36, gz * 1.22), subdivisions=3), c)
    for sx in (-1, 1):   # shoulder / triceps mass
        b.add(nh.ellipsoid((sx * gy * 0.55, L.ys + 0.02, L.zf + gz * 0.1), (gy * 0.55, 0.16, gz * 0.95), subdivisions=3), c)
    # robust forearms: a smooth taper from the elbow to the wrist instead of the builder's cuff
    r = s.leg_r[0]
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        elbow = Vector((x, L.ys + r * 0.6, s.leg_f * 0.88))
        wrist = Vector((x, L.ys + st * 0.55, s.leg_f * 0.36))
        b.add(nh.tube([tuple(elbow + Vector((0, 0, r * 0.8))), tuple(elbow.lerp(wrist, 0.45)), tuple(wrist)],
                      [r * 1.3, r * 1.12, r * 0.8], sides=12, scale_xy=(0.9, 1.1)), c)


def muzzle(color, amount=0.6):
    """A dark muzzle (restorations) fading in from below the eyes to the nose, darkest on the bridge and lips."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        if t < 0.40 or (d - L.F * d.dot(L.F)).length > s.head_len * 0.45:
            return c
        return nh.lerp(c, color, amount * nh.smoothstep(0.42, 0.86, t))
    return f


def mouth(color=(0.04, 0.03, 0.03)):
    """Dark lip line along the side of the muzzle, curving up at the corner of the mouth."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.47 < t < 1.05 and abs(d.x) > 0.02:
            lip = -0.115 + 0.05 * nh.smoothstep(0.66, 0.48, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.026)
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
    """A rounded, cupped ear (Uchytel / Siliceo restorations, bear-like rather than a wolf's tall
    point): a thin shell, broad at the base and round at the tip, opening forward and a little out,
    with a darker inside. Crisp (not voxel-fused) so it stays thin."""
    HL = L.s.head_len
    o = Vector(L.h(0.19, sx * 0.17, 0.12))
    base, n = surf.hit(o, (sx * 0.55, 0, 1.0))
    base = base - n * 0.012
    up = Vector((sx * 0.38, 0.12, 1.0)).normalized()          # leaning out and slightly back
    face = Vector((sx * 0.55, -1.0, 0.0)).normalized()        # the opening looks forward-out
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.145, 0.062                                     # ear height, half-width at the widest
    rows, cols = 7, 9
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * (1.0 - u ** 2.6) ** 0.5 * (0.85 + 0.15 * math.sin(math.pi * min(1.0, u * 1.6)))
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.020 * (1 - v * v) * (1 - u * 0.7)        # hollow in front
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
    inner = tuple(c * 0.45 for c in coat)
    rim = tuple(c * 0.75 for c in coat)

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            k = nh.smoothstep(0.85, 0.35, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(rim, inner, k)
        return rim
    mb.add(bm, col)


def nose_and_canines(mb, L, surf):
    s = L.s
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        ear(mb, L, surf, sx, coat)
    # a big, blunt rhinarium: wider than tall, overhanging the upper lip, with comma nostrils
    p, n = surf.hit(L.h(0.8, 0, 0.065), L.F)
    nose = (0.11, 0.10, 0.10)
    c = p - L.F * 0.008
    mb.add(nh.ellipsoid(tuple(c), (0.032, 0.026, 0.022), subdivisions=3, rotation=_rot(L.F, L.U)), nose)
    for sx in (-1, 1):
        nos = c + L.F * 0.020 + Vector((sx * 0.013, 0, 0)) - L.U * 0.002
        mb.add(nh.ellipsoid(tuple(nos), (0.007, 0.005, 0.009), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.4, 0, 0)), L.U)), (0.01, 0.008, 0.008))
    # dark almond eye surround (the restorations' dark eye patch; wolf / bear eyes sit in a slanted
    # lid opening, not as round beads)
    for sx in (-1, 1):
        o = Vector(L.h(s.eye_t, 0, s.head_r[1] / s.head_len * s.eye_u))
        pe, ne = surf.hit(o, (sx, 0, 0.0))
        r = s.eye_r
        long_ax = (L.F * 1.0 - L.U * 0.35)
        long_ax = (long_ax - ne * long_ax.dot(ne)).normalized()
        up = ne.cross(long_ax).normalized() * sx
        rot = Matrix((long_ax, ne.cross(long_ax).normalized(), ne)).transposed()
        mb.add(nh.ellipsoid(tuple(pe - ne * r * 0.12 + long_ax * r * 0.15), (r * 1.45, r * 0.75, r * 0.3), subdivisions=2,
                            rotation=rot), (0.15, 0.105, 0.075))   # subtle surround (a black one read as cartoon brows)
    # upper canines: rooted inside the lip, only the lower half shows below it
    for sx in (-1, 1):
        o = Vector(L.h(0.88, sx * 0.075, -0.03))
        lip, _n = surf.hit(o, (0, 0, -1))
        root = lip + Vector((0, 0, 0.02))
        mb.add(q.bent_tube(root, (0, -0.15, -1), 0.052, 0.013, tip_r=0.003, bend=(0, 0.25, 0)),
               nh.horn_gradient(root, root + Vector((0, 0, -0.06)), (0.80, 0.76, 0.64), (0.93, 0.91, 0.85)),
               alpha=nh.IVORY_ALPHA)


SPEC = q.Spec(
    name="AmphicyonIngensRest" if REST else "AmphicyonIngens",
    rest=REST,
    # bear-like bulk (Uchytel restoration, AMNH mount three-quarter): r0's trunk and legs were wolf-slim
    leg_f=0.54, leg_h=0.54, length=0.86, girth=(0.26, 0.255), belly=1.0,
    hump=0.10, hump_y=-0.42,
    leg_r=(0.102, 0.097), leg_taper=0.68, foot="plantigrade", foot_r=1.05, stride=0.14,
    neck_len=0.26, neck_angle=30, neck_r=(0.22, 0.145),
    head_len=0.52, head_r=(0.09, 0.10), snout_r=(0.03, 0.032), head_pitch=12, cranium=1.0, jaw=0.8,
    eye_t=0.48, eye_u=0.88, eye_r=0.022,
    ears="none",
    tail_len=0.98, tail_r=0.09, tail_droop=0.42,
    coat=(0.50, 0.38, 0.26), dark=(0.30, 0.21, 0.14), pale=(0.72, 0.62, 0.48),
    pattern=q.combine(muzzle((0.20, 0.15, 0.12)), mouth()),
    extra=head, extra_details=nose_and_canines,
    shag=0.009, voxel=0.017, max_tris=6600,
)

if __name__ == "__main__":
    q.main(SPEC)
