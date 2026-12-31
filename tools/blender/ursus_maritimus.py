"""
Procedural polar bear (Ursus maritimus, Pleistocene to today, Arctic) for map
colonies.

The largest living land carnivore, males about 2.4-2.6 m long and up to 700 kg:
a long body and neck, a relatively small, narrow head with a Roman nose, small
round ears, huge furry paws and a stub tail. Thick creamy-white fur over black
skin, with a black nose and dark eyes.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the resting pose (UrsusMaritimusRest.fbx, species.json restModel) - curled up lying on
the belly/side, legs tucked under and behind, head lowered to rest near the forepaws: nh_neo_quad's
opt-in rest=True (rest_spec lowers leg_f/leg_h so the chest and flank settle near the ground; the
torso, neck and head are built from that lowered Spec, so this script's own head()/body()/face
paint/eye and ear placement - all Layout-relative - stay self-consistent automatically).

Usage:
  blender --background --python tools/blender/ursus_maritimus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/UrsusMaritimus.fbx (--rest: UrsusMaritimusRest.fbx)
"""

import math  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# Face (see the dossier's "Face" paragraph). Head profile in head-axis units (fractions of head_len): t
# along the axis (0 = occiput, 1 = nose), top / bottom of the outline above / below the axis and the
# half-width. Measured on side-profile photos (Zoo Praha "Ursus maritimus, ZOO Praha 675", "Ursus maritimus
# 02") and front-face photos (Churchill WMA polar bear10, "Polarbaer 1 2004-11-17"): a long, fairly narrow
# head with an almost straight, faintly Roman profile and hardly any stop, the eye a little in front of
# mid-head, a long blunt muzzle about as wide as deep (depth at the nose ~0.55 of depth at the eye), a
# big black nose pad overhanging the tip, a long dark lip line back to below the eye, small round ears
# low on the back corners. From the front: widest across the furred cheeks below the ears, narrowing
# to a muzzle ~0.45 of that width.
HEAD = [
    (-0.14, 0.30, -0.32, 0.34),
    (0.04, 0.36, -0.37, 0.44),
    (0.20, 0.375, -0.37, 0.50),    # wide cheeks (head-on face photo: muzzle ~0.45 of face width)
    (0.36, 0.35, -0.34, 0.47),
    (0.50, 0.29, -0.29, 0.355),
    (0.60, 0.235, -0.255, 0.26),
    (0.72, 0.19, -0.225, 0.215),
    (0.86, 0.165, -0.205, 0.215),   # broad, blunt muzzle (head-on photo)
    (0.97, 0.15, -0.185, 0.198),
    (1.04, 0.13, -0.145, 0.170),
    (1.075, 0.085, -0.07, 0.10),
    (1.09, 0.02, -0.0, 0.03),
]


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units) for the soft features the voxel fuse keeps: a low brow over the eyes,
    furred cheeks below and behind the eyes, the masseter, hanging upper lips and a shallow socket."""
    side = abs(x)
    d = 0.0
    d += 0.022 * _g(t, 0.48, 0.05) * _g(z, 0.60, 0.20) * side          # brow
    d += 0.040 * _g(t, 0.32, 0.12) * _g(z, -0.20, 0.40) * side         # cheek fur / zygomatic
    d += 0.018 * _g(t, 0.16, 0.09) * _g(z, -0.60, 0.30) * side         # masseter
    d += 0.016 * nh.smoothstep(0.60, 0.72, t) * (1 - nh.smoothstep(0.96, 1.04, t)) * _g(z, -0.45, 0.22) * side  # lips
    d -= 0.010 * _g(t, 0.56, 0.03) * _g(z, 0.45, 0.16) * side         # socket in front of the brow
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
    """A lofted polar-bear head (egg / rounded-trapezoid cross-sections) replacing the builder's
    ellipsoid and cone snout, which tapered to a point like a tapir's or anteater's snout."""
    s = L.s
    sides = 36
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 6):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        narrow = 0.20 - 0.10 * nh.smoothstep(0.50, 0.75, t)     # jaw a little narrower than the cheeks
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # flat-topped forehead and muzzle bridge (superellipse)
                e = 2.0 / 2.7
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
    b.add(bm, q.colour_of(s, q.COAT))


def _head_tu(co, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    return d.dot(L.F) / s.head_len, d.dot(L.U) / s.head_len, d


def _face_paint(co, n, c, s):
    """Black skin shows through the short fur round the nose and lips: a grey-washed muzzle tip,
    darkest on the lips."""
    t, u, d = _head_tu(co, s)
    if t < 0.70 or (d - q.Layout(s).F * (t * s.head_len)).length > s.head_len * 0.35:
        return c
    k = nh.smoothstep(0.64, 0.92, t)
    lip = nh.smoothstep(-0.04, -0.14, u)
    # (face photos: the muzzle stays cream; only the lips and the rim round the nose are dark)
    return nh.lerp(c, (0.12, 0.115, 0.11), min(0.85, 0.18 * k * k + 0.5 * lip * nh.smoothstep(0.62, 0.78, t)))


def _rot(out, up=(0, 0, 1)):
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """A small, round, furred bear ear low on the back corner of the head, opening forward and out:
    a thin cupped shell with a slightly darker inside. Crisp (not voxel-fused) so it stays thin."""
    HL = L.s.head_len
    o = Vector(L.h(0.17, sx * 0.36, 0.26))
    base, n = surf.hit(o, (sx * 0.8, 0, 1.0))
    base = base - n * 0.008
    up = Vector((sx * 0.75, 0.15, 1.0)).normalized()
    face = Vector((sx * 0.55, -1.0, 0.0)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = HL * 0.155, HL * 0.115
    rows, cols = 7, 9
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * max(0.0, 1.0 - ((u * 1.25 - 0.25) if u > 0.2 else 0.0) ** 2) ** 0.5
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = HL * 0.035 * (1 - v * v) * (1 - u * 0.6)
            th = HL * (0.022 + 0.03 * (1 - u))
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
        bm.faces.new([front[rows][j], front[rows][j + 1], back[rows][j + 1], back[rows][j]])
        bm.faces.new([front[0][j], back[0][j], back[0][j + 1], front[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    inner = tuple(c * 0.78 for c in coat)
    rim = coat

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            k = nh.smoothstep(0.85, 0.35, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(rim, inner, k)
        return rim
    mb.add(bm, col)


def face_details(mb, L, surf):
    """Ears, a long black lip line and a big black nose pad with comma nostrils."""
    s = L.s
    HL = s.head_len
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        ear(mb, L, surf, sx, coat)
    for sx in (-1, 1):
        pts = []
        for i in range(10):
            t = 1.06 - i * 0.052
            u = -0.135 + 0.05 * nh.smoothstep(0.66, 0.58, t)
            p, n = surf.hit(L.h(t, 0, u), (sx, 0, 0))
            pts.append(tuple(p - n * 0.002))
        mb.add(nh.tube(pts, [0.0035] * 9 + [0.0015], sides=6), (0.03, 0.028, 0.026))
    p, n = surf.hit(L.h(0.8, 0, 0.05), L.F)
    nose = (0.03, 0.028, 0.027)
    c = p - L.F * HL * 0.01
    mb.add(nh.ellipsoid(tuple(c), (HL * 0.10, HL * 0.075, HL * 0.06), subdivisions=3, rotation=_rot(L.F, L.U)), nose)
    for sx in (-1, 1):
        nos = c + L.F * HL * 0.045 + Vector((sx * HL * 0.042, 0, 0)) - L.U * HL * 0.01
        mb.add(nh.ellipsoid(tuple(nos), (HL * 0.02, HL * 0.026, HL * 0.014), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.5, 0, 0)), L.U)), (0.005, 0.004, 0.004))


_SURF = {}
_orig_details, _orig_set_eye = q.details, q.set_eye


def _details(mb, L, surf):
    _SURF["surf"], _SURF["L"] = surf, L
    _orig_details(mb, L, surf)


def _set_eye(mb, at, out, r, skin, forward, **kw):
    """Small, dark, black-rimmed eyes set forward-out at the front corners of the forehead (the
    builder's purely sideways ray put them on the sides of the head, and its iris was light brown)."""
    L, surf = _SURF["L"], _SURF["surf"]
    s = L.s
    sx = 1.0 if Vector(at).x > 0 else -1.0
    o = Vector(L.h(s.eye_t, 0, s.head_r[1] / s.head_len * s.eye_u))
    p, n = surf.hit(o, Vector((sx * 0.85, 0, 0)) + L.F * 0.45)
    kw["iris"] = (0.07, 0.045, 0.03)
    # ring and lid in a grey, not the near-black skin: a black lid rim read as a cartoon eyebrow
    _orig_set_eye(mb, p - n * r * 0.18, n, r, (0.62, 0.59, 0.52), forward, **kw)


q.details, q.set_eye = _details, _set_eye


def five_claws(b, L):
    """Bears have five clawed toes on every foot (the builder lays out four): re-lay each foot's
    claws as a fan of five, the middle three longest."""
    s = L.s
    old = list(s._claws)
    s._claws.clear()
    for i in range(0, len(old) - 3, 4):
        tip0, d0, r0 = old[i]
        fr = r0 * 2.0
        a0 = -0.7
        sole = tip0 - Vector((math.sin(a0) * fr * 0.9, -math.cos(a0) * fr * 0.5 - fr * 0.3, fr * 0.25))
        for k, a in enumerate((-0.82, -0.41, 0.0, 0.41, 0.82)):
            tip = sole + Vector((math.sin(a) * fr * 0.92, -math.cos(a) * fr * 0.5 - fr * 0.3, fr * 0.22))
            s._claws.append((tip, Vector((math.sin(a) * 0.3, -1, -0.55)).normalized(),
                             fr * (0.42 if k in (0, 4) else 0.5)))


def body(b, L):
    """Pear-shaped from above (narrow shoulders and long neck, broad belly and hips) and a soft,
    slightly sagging fur-fringed belly line, then the five-clawed feet."""
    s = L.s
    gy, gz = s.girth
    y = s.length * 0.16
    b.add(nh.ellipsoid((0, y, L.axis_z(y) - gz * 0.08), (gy * 1.08, s.length * 0.46, gz * 0.96), subdivisions=3), s.coat)
    five_claws(b, L)


REST = "--rest" in sys.argv       # curled lying pose (…Rest.fbx), opt-in: default behaviour is unchanged

SPEC = q.Spec(
    name="UrsusMaritimusRest" if REST else "UrsusMaritimus",
    rest=REST,
    leg_f=0.36, leg_h=0.39, length=0.88, girth=(0.27, 0.31), belly=1.0,
    hump=0.05, hump_y=0.25,
    leg_r=(0.085, 0.09), leg_taper=0.75, foot="plantigrade", foot_r=1.25, stride=0.12,
    neck_len=0.34, neck_angle=14, neck_r=(0.20, 0.13),
    head_len=0.30, head_r=(0.06, 0.06), snout_r=(0.03, 0.03), head_pitch=12, jaw=0.0, cranium=1.0,
    eye_t=0.53, eye_u=0.55, eye_r=0.023, skin=(0.10, 0.09, 0.085),
    ears="none",
    tail_len=0.07, tail_r=0.04, tail_droop=0.8,
    coat=(0.93, 0.88, 0.74), dark=(0.86, 0.80, 0.64), pale=(0.97, 0.95, 0.89), countershade=0.4,
    pattern=_face_paint, extra=lambda b, L: (body(b, L), head(b, L)), extra_details=face_details,
    shag=0.012, voxel=0.018, max_tris=6500,
)

if __name__ == "__main__":
    q.main(SPEC)
