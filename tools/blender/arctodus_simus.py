"""
Procedural giant short-faced bear (Arctodus simus, Pleistocene of North
America) for map colonies.

One of the largest carnivorous land mammals, standing about 1.6 m at the
shoulder on all fours: long legs, a shoulder hump with the back sloping to the
hips, a short back, a broad head with a short, deep muzzle and black nose pad,
small round ears and a stub tail. Dark brown-black shaggy coat (recovered hair
is black and coarse) with a paler muzzle (inferred). Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

--rest: the curled-up lying pose (ArctodusSimusRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose, the same mechanism as
ursus_maritimus.py's own rest pose.

Usage:
  blender --background --python tools/blender/arctodus_simus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ArctodusSimus.fbx (--rest: ArctodusSimusRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# Face (see the dossier's "Face" paragraph). Head profile in head-axis units (fractions of head_len): t
# along the axis (0 = occiput, 1 = nose), top / bottom of the outline above / below the axis and the
# half-width. Measured on the Royal Tyrrell / Cleveland / Page Museum skulls (orbit ~0.40 of skull length
# from the front, very broad zygomatic arches, a short, deep, blunt rostrum under a steep, high forehead)
# and the Sergio De la Rosa restoration (side face: eye to nose ~0.43 of head length, muzzle about as deep
# as it is long), with the soft face of the spectacled and brown bears (front-face photos): a broad round
# face widest over the furred cheeks, small forward-set eyes at the corners of a flat forehead, a clear
# stop, a short boxy-but-rounded muzzle ~0.5 of the cheek width and a big black nose pad.
HEAD = [
    (-0.30, 0.10, -0.16, 0.16),   # the occiput tapers into the neck (a flat back cap read as a box on the withers)
    (-0.10, 0.30, -0.36, 0.38),   # small rounded occiput (a big flat cap stuck up behind the low-carried head)
    (0.04, 0.52, -0.53, 0.58),
    (0.22, 0.54, -0.57, 0.64),
    (0.40, 0.52, -0.56, 0.64),
    (0.53, 0.45, -0.51, 0.55),
    (0.62, 0.34, -0.46, 0.38),
    (0.72, 0.275, -0.43, 0.30),
    (0.86, 0.265, -0.385, 0.275),
    (0.99, 0.265, -0.33, 0.255),
    (1.07, 0.255, -0.255, 0.235),
    (1.12, 0.225, -0.15, 0.18),
    (1.145, 0.15, -0.02, 0.10),
]


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units) for the soft features the voxel fuse keeps: brows over the eyes,
    furred cheek ruffs (bears are widest just below and behind the eyes), the masseter, the hanging
    upper lips and a shallow socket in front of the brow."""
    side = abs(x)
    d = 0.0
    d += 0.040 * _g(t, 0.52, 0.05) * _g(z, 0.60, 0.20) * side          # brow
    d += 0.050 * _g(t, 0.36, 0.11) * _g(z, -0.25, 0.40) * side         # cheek ruff / zygomatic
    d += 0.020 * _g(t, 0.20, 0.09) * _g(z, -0.60, 0.30) * side          # masseter
    d += 0.020 * nh.smoothstep(0.62, 0.74, t) * (1 - nh.smoothstep(0.95, 1.03, t)) * _g(z, -0.40, 0.22) * side  # lips
    d -= 0.012 * _g(t, 0.585, 0.03) * _g(z, 0.50, 0.16) * side         # socket in front of the brow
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
    """A lofted bear head (egg / rounded-trapezoid cross-sections) replacing the builder's ellipsoid
    and cone snout, which read as a long, tapering dog or tapir snout rather than a short-faced bear."""
    s = L.s
    HL = s.head_len
    sides = 36
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 6):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        narrow = 0.22 - 0.14 * nh.smoothstep(0.50, 0.75, t)     # jaw a little narrower than the cheeks
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # broad, flat forehead and muzzle bridge (superellipse)
                e = 2.0 / (2.55 - 0.3 * nh.smoothstep(0.55, 0.75, t))   # domed, not a flat box (front photos)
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
    # a smooth egg over the short, fat neck tube: with the head carried low the tube's flat rim stood
    # up above the withers as a box
    n0, n1 = L.neck0, L.head0
    mid = n0.lerp(n1, 0.2)
    b.add(nh.ellipsoid(tuple(mid), (s.neck_r[0] * 0.9, (n1 - n0).length * 0.5 + s.neck_r[0] * 0.45,
                                    s.neck_r[0] * 0.98), subdivisions=3), q.colour_of(s, q.COAT))


def _head_tu(co, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    return d.dot(L.F) / s.head_len, d.dot(L.U) / s.head_len, abs(d.x) / s.head_len, d


def _face_paint(co, n, c, s):
    """Paler tan muzzle in front of the eyes (inferred from tremarctine relatives and the usual
    restorations), darker on the bridge; the rest of the coat stays dark."""
    t, u, x, d = _head_tu(co, s)
    if t < 0.45 or (d - q.Layout(s).F * (t * s.head_len)).length > s.head_len * 0.55:
        return c
    k = nh.smoothstep(0.54, 0.68, t)
    c = nh.lerp(c, (0.46, 0.36, 0.25), 0.85 * k * (1 - 0.35 * nh.smoothstep(0.12, 0.22, u)))
    return c


def _rot(out, up=(0, 0, 1)):
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """A small, round, cupped bear ear high on the back corner of the head, opening forward and a
    little out: a thin shell with a darker inside. Crisp (not voxel-fused) so it stays thin."""
    HL = L.s.head_len
    o = Vector(L.h(0.20, sx * 0.45, 0.36))
    base, n = surf.hit(o, (sx * 0.6, 0, 1.0))
    base = base - n * 0.010
    up = Vector((sx * 0.45, 0.10, 1.0)).normalized()
    face = Vector((sx * 0.45, -1.0, 0.0)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = HL * 0.27, HL * 0.19
    rows, cols = 7, 9
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * max(0.0, 1.0 - ((u * 1.25 - 0.25) if u > 0.2 else 0.0) ** 2) ** 0.5
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = HL * 0.05 * (1 - v * v) * (1 - u * 0.6)
            th = HL * (0.02 + 0.03 * (1 - u))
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
    inner = tuple(c * 0.45 for c in coat)
    rim = tuple(c * 0.85 for c in coat)

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            k = nh.smoothstep(0.85, 0.35, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(rim, inner, k)
        return rim
    mb.add(bm, col)


def face_details(mb, L, surf):
    """Ears and a big black nose pad with comma nostrils."""
    s = L.s
    HL = s.head_len
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        ear(mb, L, surf, sx, coat)
    # mouth line: a thin dark lip edge along each side of the muzzle, from under the nose back to the
    # corner of the mouth below the eye, curving up a little at the corner (the fused face is too
    # coarse to carry it as paint)
    for sx in (-1, 1):
        pts = []
        for i in range(9):
            t = 1.065 - i * 0.052
            u = -0.20 + 0.06 * nh.smoothstep(0.78, 0.66, t)
            p, n = surf.hit(L.h(t, 0, u), (sx, 0, 0))
            pts.append(tuple(p - n * 0.002))
        mb.add(nh.tube(pts, [0.0035] * 8 + [0.0015], sides=6), (0.035, 0.028, 0.022))
    p, n = surf.hit(L.h(0.8, 0, 0.11), L.F)
    nose = (0.03, 0.025, 0.02)
    c = p - L.F * HL * 0.012
    mb.add(nh.ellipsoid(tuple(c), (HL * 0.115, HL * 0.09, HL * 0.065), subdivisions=3, rotation=_rot(L.F, L.U)), nose)
    for sx in (-1, 1):
        nos = c + L.F * HL * 0.052 + Vector((sx * HL * 0.048, 0, 0)) - L.U * HL * 0.012
        mb.add(nh.ellipsoid(tuple(nos), (HL * 0.022, HL * 0.03, HL * 0.016), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.5, 0, 0)), L.U)), (0.005, 0.004, 0.004))


# Proportions from the FMNH P 24880 skeletal (scaled side view) and a fleshed restoration
# (Sergio De la Rosa), cross-checked on the Page Museum / FMNH mounts: shoulder height : snout-rump
# length ~0.66, back sloping down to the hips (hip ~0.9 of shoulder height), short back
# (shoulder-hip joints ~0.5 of length), deep chest, short thick neck with the head carried
# about level with the back, broad short-snouted head ~0.22 of length, thick legs, big paws,
# stub tail.
_SURF = {}
_orig_details, _orig_set_eye = q.details, q.set_eye


def _eye_hit(L, surf, sx):
    s = L.s
    o = Vector(L.h(s.eye_t, 0, s.head_r[1] / s.head_len * s.eye_u))
    return surf.hit(o, Vector((sx * 0.80, 0, 0)) + L.F * 0.60)


def _details(mb, L, surf):
    _SURF["surf"], _SURF["L"] = surf, L
    _orig_details(mb, L, surf)


def _set_eye(mb, at, out, r, skin, forward, **kw):
    """Bear eyes look forward-out from the corners of the forehead, beside the stop; the builder
    finds the eye with a purely sideways ray, which put them on the sides of the head."""
    L, surf = _SURF["L"], _SURF["surf"]
    s = L.s
    p, n = _eye_hit(L, surf, 1.0 if Vector(at).x > 0 else -1.0)
    _orig_set_eye(mb, p - n * r * 0.18, n, r, skin, forward, **kw)


q.details, q.set_eye = _details, _set_eye

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="ArctodusSimusRest" if REST else "ArctodusSimus",
    rest=REST,
    # long-legged (De la Rosa restoration + FMNH P 24880 skeletal: chest bottom ~0.47 and flank ~0.45 of
    # the shoulder / hip height); r0 had stubby, thick legs under a sagging belly
    leg_f=0.64, leg_h=0.56, length=0.82, girth=(0.31, 0.27), belly=1.0,   # broad bear trunk (top/front)
    hump=0.12, hump_y=-0.36,
    leg_r=(0.092, 0.100), leg_taper=0.78, foot="plantigrade", foot_r=1.0, stride=0.14,
    neck_len=0.17, neck_angle=6,   # head carried low, below the hump (restoration)
    neck_r=(0.20, 0.19),
    head_len=0.30, head_r=(0.07, 0.07), snout_r=(0.03, 0.03), head_pitch=24, jaw=0.0, cranium=1.0,
    eye_t=0.53, eye_u=0.48, eye_r=0.030,
    ears="none",
    tail_len=0.06, tail_r=0.04, tail_droop=0.9,
    coat=(0.20, 0.145, 0.10), dark=(0.11, 0.08, 0.055), pale=(0.42, 0.33, 0.23), countershade=0.45,
    pattern=_face_paint, extra=head, extra_details=face_details,
    shag=0.018, voxel=0.018, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)
