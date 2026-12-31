"""
Procedural Agriotherium africanum (Late Miocene to Early Pliocene, South Africa:
Langebaanweg) for map colonies. A huge, long-legged, lightly built short-faced
bear about 2 m long: a broad, domed head with a short, deep muzzle, small round
ears, a low shoulder hump, long legs on big plantigrade paws and a stub tail.
Coat colour is inferred (dark brown, paler muzzle). See
tools/dossiers/animals/agriotherium_africanum.md.

Built with nh_neo_quad.py plus this script's own bear parts, which the other
bears in this batch (ailurarctos_lufengensis.py, ursavus_elmensis.py) import:
  * install(cfg): a lofted bear head from a measured profile (cranium, stop,
    muzzle, cheek ruffs, brows, lips), cupped round ears, a black nose pad with
    comma nostrils, a mouth line, forward-set eyes and thick bear paws (toe
    bulges + claws) in place of the builder's flat plantigrade pads.
Faces -Y, pivot on the ground.

--rest: the curled-up lying pose (AgriotheriumAfricanumRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
install()'s own q.feet override (the thick bear paw) stays installed for the REST legs too, since
leg_front_rest/leg_hind_rest call feet() by the same shared name.

Usage:
  blender --background --python tools/blender/agriotherium_africanum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AgriotheriumAfricanum.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# ------------------------------------------------------------------ bear kit (also used by the other bears)

BEAR = {}
_SURF = {}
_orig = {}


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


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


def _head_offset(t, x, z):
    """Radial push (head units): brows, cheek ruffs, masseter, hanging lips, socket before the brow."""
    C = BEAR
    side = abs(x)
    et = C.get("eye_t", 0.52)
    d = 0.0
    d += C.get("brow", 0.04) * _g(t, et, 0.05) * _g(z, 0.60, 0.20) * side
    d += C.get("cheek", 0.05) * _g(t, C.get("cheek_t", 0.36), 0.11) * _g(z, -0.25, 0.40) * side
    d += C.get("masseter", 0.02) * _g(t, 0.20, 0.09) * _g(z, -0.60, 0.30) * side
    m0, m1 = C.get("lip_t", (0.62, 0.74, 0.95, 1.03))[:2], C.get("lip_t", (0.62, 0.74, 0.95, 1.03))[2:]
    d += C.get("lips", 0.02) * nh.smoothstep(*m0, t) * (1 - nh.smoothstep(*m1, t)) * _g(z, -0.40, 0.22) * side
    d -= 0.012 * _g(t, et + 0.065, 0.03) * _g(z, 0.50, 0.16) * side
    return d


def head(b, L):
    """A lofted bear head (egg / rounded-trapezoid cross-sections) instead of the builder's
    ellipsoid and cone snout (a tapir-like tube)."""
    s = L.s
    sides = 36
    bm = bmesh.new()
    rings = []
    rows = _catmull(BEAR["HEAD"], 6)
    for t, top, bot, w in rows:
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        mt = BEAR.get("muzzle_t", 0.62)
        narrow = 0.22 - 0.14 * nh.smoothstep(mt - 0.12, mt + 0.13, t)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # broad, flat forehead and muzzle bridge (superellipse)
                e = 2.0 / (3.2 - 0.5 * nh.smoothstep(mt - 0.07, mt + 0.13, t))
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
    if BEAR.get("body_extra"):
        BEAR["body_extra"](b, L)


def _head_tu(co, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    return d.dot(L.F) / s.head_len, d.dot(L.U) / s.head_len, abs(d.x) / s.head_len, d


def face_paint(co, n, c, s):
    """Muzzle colour in front of the eyes (BEAR['muzzle'], fading up the bridge), optional eye
    patches and ear colour, then BEAR['pattern'] for the rest."""
    C = BEAR
    if C.get("pattern"):
        c = C["pattern"](co, n, c, s)
    t, u, x, d = _head_tu(co, s)
    near_head = t > -0.2 and (d - q.Layout(s).F * (t * s.head_len)).length < s.head_len * 0.7
    if near_head and C.get("muzzle") and t > 0.45:
        m0 = C.get("muzzle_from", 0.54)
        k = nh.smoothstep(m0, m0 + 0.14, t)
        c = nh.lerp(c, C["muzzle"], C.get("muzzle_amount", 0.85) * k * (1 - 0.35 * nh.smoothstep(0.12, 0.22, u)))
    if near_head and C.get("patch"):
        et, eu = C.get("patch_t", C.get("eye_t", 0.52) - 0.02), C.get("patch_u", 0.20)
        rt, ru, rx = C.get("patch_r", (0.12, 0.10, 0.20))
        dd = ((t - et) / rt) ** 2 + ((u - eu) / ru) ** 2 + ((x - C.get("patch_x", 0.30)) / rx) ** 2
        if dd < 1:
            c = nh.lerp(c, C["patch"], nh.smoothstep(1.0, 0.35, dd))
    return c


def head_shag(co, s):
    """shag_mask: smooth the face (the fur displacement made the lofted face lumpy)."""
    t, u, x, d = _head_tu(co, s)
    if t > 0.0 and (d - q.Layout(s).F * (t * s.head_len)).length < s.head_len * 0.75:
        return BEAR.get("face_shag", 0.25) + (1 - BEAR.get("face_shag", 0.25)) * nh.smoothstep(0.35, 0.0, t)
    return 1.0


def _rot(out, up=(0, 0, 1)):
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """A round, cupped bear ear high on the back corner of the head (a thin shell, darker inside)."""
    C = BEAR
    HL = L.s.head_len
    et, es, eu = C.get("ear_at", (0.20, 0.45, 0.36))
    o = Vector(L.h(et, sx * es, eu))
    base, n = surf.hit(o, (sx * 0.6, 0, 1.0))
    base = base - n * 0.010
    up = Vector((sx * C.get("ear_splay", 0.45), 0.10, 1.0)).normalized()
    face = Vector((sx * 0.45, -1.0, 0.0)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = HL * C.get("ear_h", 0.27), HL * C.get("ear_w", 0.19)
    point = C.get("ear_point", 0.0)   # 0 round, 1 more pointed (bear-dog-like)
    rows, cols = 8, 10
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        if u > 0.2:
            w = W * max(0.0, 1.0 - (u * 1.25 - 0.25) ** (2 - point)) ** (0.5 + point * 0.4)
        else:
            w = W * (0.85 + 0.75 * u)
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
    ec = C.get("ear_col", coat)
    inner = C.get("ear_inner", tuple(c * 0.45 for c in ec))
    rim = tuple(c * 0.9 for c in ec)

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            k = nh.smoothstep(0.85, 0.35, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(rim, inner, k)
        return rim
    mb.add(bm, col)


def face_details(mb, L, surf):
    """Ears, a black nose pad with comma nostrils and a mouth line."""
    C = BEAR
    s = L.s
    HL = s.head_len
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        ear(mb, L, surf, sx, coat)
    tip_t = C["HEAD"][-1][0]
    lip_u = C.get("mouth_u", -0.20)
    for sx in (-1, 1):
        pts = []
        for i in range(9):
            t = tip_t - 0.08 - i * C.get("mouth_step", 0.052)
            u = lip_u + 0.06 * nh.smoothstep(tip_t - 0.36, tip_t - 0.48, t)
            p, n = surf.hit(L.h(t, 0, u), (sx, 0, 0))
            pts.append(tuple(p - n * 0.002))
        mb.add(nh.tube(pts, [HL * C.get("mouth_r", 0.012)] * 8 + [HL * 0.005], sides=6), (0.035, 0.028, 0.022))
    nu = C.get("nose_u", 0.11)
    p, n = surf.hit(L.h(tip_t - 0.35, 0, nu), L.F)
    nose = (0.03, 0.025, 0.02)
    ns = C.get("nose", 1.0)
    c = p - L.F * HL * 0.012
    mb.add(nh.ellipsoid(tuple(c), (HL * 0.115 * ns, HL * 0.09 * ns, HL * 0.065 * ns), subdivisions=3,
                        rotation=_rot(L.F, L.U)), nose)
    for sx in (-1, 1):
        nos = c + L.F * HL * 0.052 * ns + Vector((sx * HL * 0.048 * ns, 0, 0)) - L.U * HL * 0.012 * ns
        mb.add(nh.ellipsoid(tuple(nos), (HL * 0.022 * ns, HL * 0.03 * ns, HL * 0.016 * ns), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.5, 0, 0)), L.U)), (0.005, 0.004, 0.004))


def _details(mb, L, surf):
    _SURF["surf"], _SURF["L"] = surf, L
    _orig["details"](mb, L, surf)


def _set_eye(mb, at, out, r, skin, forward, **kw):
    """Bear eyes look forward-out from the corners of the forehead, beside the stop."""
    L, surf = _SURF["L"], _SURF["surf"]
    s = L.s
    sx = 1.0 if Vector(at).x > 0 else -1.0
    o = Vector(L.h(s.eye_t, 0, s.head_r[1] / s.head_len * s.eye_u))
    fw = BEAR.get("eye_fwd", 0.60)
    p, n = surf.hit(o, Vector((sx * 0.80, 0, 0)) + L.F * fw)
    _orig["set_eye"](mb, p - n * r * 0.18, n, r, BEAR.get("eye_skin", skin), forward, **kw)


def _feet(b, L, top, foot, r, front):
    """A thick bear paw: the sole flat on the ground but the paw a rounded, deep mass, five toe
    bulges in an arc at the front, claws (crisp, via the builder's claw list). Front paws broad
    and short, hind paws long-soled."""
    s = L.s
    if s.foot != "plantigrade":
        return _orig["feet"](b, L, top, foot, r, front)
    lc = q.colour_of(s, q.LEG)
    fr = r * 1.15 * s.foot_r
    if front:
        ln, wd, ht = fr * 1.25, fr * 1.05, fr * 0.72
        heel = foot + Vector((0, fr * 0.25, 0))
    else:
        ln, wd, ht = fr * 1.7, fr * 0.95, fr * 0.66
        heel = foot + Vector((0, fr * 0.55, 0))
    wrist = foot + Vector((0, fr * 0.1, ht * 1.35))
    b.add(nh.tube([tuple(top), tuple(wrist)], [r, r * 1.0], sides=12), lc)
    centre = heel + Vector((0, -ln * 0.55, ht * 0.95))
    b.add(nh.ellipsoid(tuple(centre), (wd, ln, ht), subdivisions=3), lc)
    toe_y = centre.y - ln * 0.78
    for i, a in enumerate((-0.80, -0.40, 0.0, 0.40, 0.80)):
        tr = wd * (0.30 if i in (0, 4) else 0.34)
        tp = Vector((foot.x + math.sin(a) * wd * 0.78, toe_y + (1 - math.cos(a)) * ln * 0.35, tr * 0.95))
        b.add(nh.ellipsoid(tuple(tp), (tr, tr * 1.15, tr * 0.95), subdivisions=2), lc)
        tip = tp + Vector((math.sin(a) * tr * 0.2, -tr * 1.0, -tr * 0.15))
        s._claws.append((tip, Vector((math.sin(a) * 0.2, -1, -0.55)).normalized(), tr * BEAR.get("claw", 1.3)))


def install(cfg):
    """Use the bear parts for this build: cfg holds HEAD (rows of t, top, bottom, half-width in
    head lengths) and the optional face settings read above."""
    BEAR.clear()
    BEAR.update(cfg)
    if not _orig:
        _orig.update(details=q.details, set_eye=q.set_eye, feet=q.feet)
    q.details, q.set_eye, q.feet = _details, _set_eye, _feet


# ------------------------------------------------------------------ Agriotherium africanum

# Head: the Langebaanweg skull (SAM-PQ-L, Hendey 1980; Commons "OR39721" views, 30 cm bar) is short
# and broad with a high, domed frons, very wide zygomata and a short, deep rostrum - the same
# "short-faced" build as Arctodus; living proxies for the soft face: spectacled and brown bears.
AGRI_HEAD = [
    (-0.12, 0.38, -0.38, 0.44),
    (0.04, 0.50, -0.52, 0.56),
    (0.22, 0.54, -0.56, 0.62),
    (0.40, 0.52, -0.55, 0.62),
    (0.53, 0.44, -0.50, 0.53),
    (0.62, 0.33, -0.45, 0.37),
    (0.72, 0.28, -0.42, 0.30),
    (0.87, 0.265, -0.38, 0.27),
    (1.00, 0.26, -0.33, 0.25),
    (1.09, 0.25, -0.25, 0.23),
    (1.14, 0.22, -0.15, 0.18),
    (1.165, 0.15, -0.02, 0.10),
]

AGRI_FACE = dict(
    HEAD=AGRI_HEAD, eye_t=0.52, brow=0.04, cheek=0.05, masseter=0.022, lips=0.02,
    muzzle=(0.40, 0.31, 0.22), muzzle_from=0.56, ear_at=(0.20, 0.45, 0.36), ear_h=0.25, ear_w=0.18,
    nose=1.0, claw=1.4,
)

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="AgriotheriumAfricanumRest" if REST else "AgriotheriumAfricanum",
    rest=REST,
    leg_f=0.50, leg_h=0.45, length=0.86, girth=(0.29, 0.29), belly=1.10, hump=0.16, hump_y=-0.32,
    leg_r=(0.095, 0.105), leg_taper=0.74, foot="plantigrade", foot_r=1.05, stride=0.15,
    neck_len=0.18, neck_angle=14, neck_r=(0.24, 0.19),
    head_len=0.31, head_r=(0.07, 0.07), snout_r=(0.03, 0.03), head_pitch=18, jaw=0.0,
    eye_t=0.52, eye_u=0.60, eye_r=0.024, ears="none",
    tail_len=0.08, tail_r=0.04, tail_droop=0.9,
    coat=(0.24, 0.17, 0.115), dark=(0.13, 0.095, 0.07), pale=(0.42, 0.33, 0.23), countershade=0.4,
    pattern=face_paint, extra=head, extra_details=face_details,
    shag=0.014, voxel=0.017, max_tris=6600,
)

if __name__ == "__main__":
    install(AGRI_FACE)
    q.main(SPEC)
