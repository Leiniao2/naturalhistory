"""
Procedural Bos primigenius (the aurochs; Middle Pleistocene to 1627, Europe,
Asia and North Africa), the wild ancestor of all cattle, for map colonies.

Bull (default): about 2.9 m head-body, 1.6-1.8 m at the shoulder, long legs,
deep chest, a strongly muscled neck and shoulders (high withers, the forehand
bigger than the rear), a long, large head with a flat forehead, long horns
growing out of the poll at ~60 degrees - out and up at the base, then forward
and in, then in and up - pale with black tips, a curly forelock between them;
pitch-black coat with a pale eel stripe down the back and a light muzzle ring.
--female: the cow (BosPrimigeniusFemale, species.json femaleModel): smaller,
slimmer neck without the shoulder bulk, shorter, more upright horns, reddish-
brown coat with the light muzzle.
See tools/dossiers/animals/bos_primigenius.md.

Built with nh_neo_quad.py plus this script's own bovid parts, which the other
bovids in this batch (ovis_canadensis.py, eotragus_sansaniensis.py) import:
  * install(cfg): a lofted bovid head from a measured profile (poll, flat
    forehead, orbits, masseter, long face, broad muzzle), leaf ears set
    sideways under the horns, horns along a measured 3D path (tapering,
    optional growth ridges), a broad nose pad with comma nostrils and a mouth
    line, and the face/muzzle colours.
Faces -Y, pivot on the ground.

--rest: the resting pose (BosPrimigeniusRest.fbx / BosPrimigeniusFemaleRest.fbx, species.json
restModel / femaleRestModel) - a lying-down sphinx pose (nh_neo_quad.py's generic opt-in
rest=True: see ursus_maritimus.py for the mechanism). This script's own bovid head/horns (install(),
extra=head) are added by this script but positioned through nh_neo_quad's own Layout.h(), so they
settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/bos_primigenius.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/BosPrimigenius.fbx (BosPrimigeniusFemale.fbx with --female;
--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# ------------------------------------------------------------------ bovid kit (also used by the other bovids)

BOV = {}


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


def _offset(t, x, z):
    """Radial push (head lengths): orbit bulges, masseter/cheek, nostril wings, the poll crest."""
    C = BOV
    side = abs(x)
    et = C.get("eye_t", 0.34)
    d = 0.0
    d += C.get("orbit", 0.03) * _g(t, et, 0.06) * _g(z, C.get("orbit_z", 0.35), 0.25) * side
    d += C.get("cheek", 0.025) * _g(t, et - 0.08, 0.12) * _g(z, -0.55, 0.30) * side
    d += C.get("nares", 0.012) * _g(t, 0.95, 0.04) * _g(z, 0.25, 0.30) * side
    d -= C.get("face_groove", 0.008) * _g(t, et + 0.18, 0.08) * _g(z, 0.15, 0.25) * side   # in front of the orbit
    return d


def head(b, L):
    """A lofted bovid head (flat-topped, narrowing under the jaws) instead of the builder's
    ellipsoid and cone snout."""
    s = L.s
    sides = 36
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(BOV["HEAD"], 5):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:   # broad flat forehead / nasal bridge
                e = 2.0 / BOV.get("flat", 3.0)
                cx = math.copysign(abs(cx) ** e, cx)
                z = abs(z) ** e
            ww = w * (1.0 - BOV.get("jaw_narrow", 0.30) * max(0.0, -z) ** 1.5)
            px, pz = cx * ww, mid + z * hh
            r = math.hypot(cx, z) or 1.0
            off = _offset(t, cx / r, z / r)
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
    if BOV.get("body_extra"):
        BOV["body_extra"](b, L)


def head_tu(co, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    u = d.dot(L.U) / s.head_len
    r = (d - L.F * d.dot(L.F)).length / s.head_len
    return t, u, abs(d.x) / s.head_len, r


def face_paint(co, n, c, s):
    """BOV['pattern'] first, then the face colour (BOV['face']), the muzzle ring (BOV['muzzle'])
    and the bare nose pad (BOV['nose_col'])."""
    C = BOV
    if C.get("pattern"):
        c = C["pattern"](co, n, c, s)
    t, u, x, r = head_tu(co, s)
    if t < -0.1 or r > 0.45:
        return c
    if C.get("face"):
        c = nh.lerp(c, C["face"], C.get("face_amount", 0.8) * nh.smoothstep(0.15, 0.30, t))
    if C.get("muzzle"):
        m0 = C.get("muzzle_from", 0.80)
        c = nh.lerp(c, C["muzzle"], nh.smoothstep(m0, m0 + 0.06, t))
    if C.get("nose_col"):
        k = nh.smoothstep(0.93, 0.97, t) * nh.smoothstep(-0.08, 0.0, u)
        c = nh.lerp(c, C["nose_col"], k)
    return c


def _rot(fwd, up):
    f = Vector(fwd).normalized()
    u = (Vector(up) - f * Vector(up).dot(f)).normalized()
    return Matrix((u.cross(f).normalized(), f, u)).transposed()


def leaf_ear(mb, L, surf, sx, cfg, coat):
    """A leaf-shaped ear (cupped, thicker at the root), held out sideways (and down or up as
    cfg['dir'] says) from under the horn base."""
    s = L.s
    HL = s.head_len
    et, es, eu = cfg["at"]
    o = Vector(L.h(et, 0, eu))
    base, n = surf.hit(o, Vector((sx, 0, 0)) + L.U * 0.2)
    base = base - n * HL * 0.01
    dx, dy, dz = cfg.get("dir", (1.0, 0.25, -0.15))
    along = Vector((sx * dx, dy, dz)).normalized()
    opening = Vector(cfg.get("open", (0.0, -1.0, 0.35)))
    opening.x *= sx
    opening = (opening - along * opening.dot(along)).normalized()
    side = along.cross(opening).normalized()
    Hn, W = HL * cfg.get("len", 0.38), HL * cfg.get("wid", 0.10)
    rows, cols = 9, 8
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        w = W * (0.45 + 0.55 * math.sin(min(1.0, u / 0.55) * math.pi * 0.5)) * (1 - nh.smoothstep(0.55, 1.0, u)) ** 0.7
        w = max(w, HL * 0.004)
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = HL * cfg.get("cup", 0.035) * (1 - v * v) * (1 - u * 0.5)
            th = HL * (0.010 + 0.02 * (1 - u))
            p = base + along * (u * Hn) + side * (v * w)
            rf.append(bm.verts.new(p - opening * cup + opening * th * 0.25))
            rb.append(bm.verts.new(p - opening * cup - opening * th))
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
    outer = cfg.get("col", coat)
    inner = cfg.get("inner", tuple(min(1.0, c * 1.6 + 0.08) for c in outer))

    def col(co, nrm):
        if Vector(nrm).dot(opening) > 0.3:
            k = nh.smoothstep(0.9, 0.3, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(outer, inner, k)
        return outer
    mb.add(bm, col)


def horn_path(mb, L, surf, sx, H):
    """A horn along a smooth 3D path. H: root (t, s, u head coords), pts = path offsets from the
    root in head lengths as (out, forward, up) model-space directions for the +x horn, r0 / r1
    radii (head lengths), flat (cross-section), ridges (amplitude of the growth rings), base and
    tip colours."""
    s = L.s
    HL = s.head_len
    t, sd, u = H["root"]
    root = Vector(L.h(t, sx * sd, u))
    if H.get("surface", True):
        p, n = surf.near(root)
        root = p - n * H["r0"] * HL * 0.35
    ctrl = [root] + [root + Vector((sx * a, -b, c)) * HL for a, b, c in H["pts"]]
    pts = [Vector(p) for p in _catmull([tuple(c) for c in ctrl], 6)]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    acc, radii = 0.0, []
    for i, p in enumerate(pts):
        if i:
            acc += (p - pts[i - 1]).length
        f = acc / total
        r = (H["r0"] + (H["r1"] - H["r0"]) * f ** H.get("taper", 1.0)) * HL
        rid = H.get("ridges", 0.0)
        if rid:
            r *= 1.0 + rid * math.sin(acc / (HL * H.get("ridge_step", 0.06)) * math.tau) * (1 - f)
        radii.append(r)
    radii[-1] = H["r1"] * HL * 0.3
    tube = nh.tube([tuple(p) for p in pts], radii, sides=H.get("sides", 12),
                   scale_xy=(1.0, H.get("flat", 1.0)) if H.get("flat", 1.0) != 1.0 else None)
    tipc = Vector(pts[-1])
    base_c, tip_c = H.get("color", (0.75, 0.68, 0.55)), H.get("tip_color", (0.08, 0.07, 0.06))
    t0 = H.get("dark_from", 0.65)

    def col(co, _n):
        k = min(1.0, (Vector(co) - root).length / max(1e-6, (tipc - root).length))
        return nh.lerp(base_c, tip_c, nh.smoothstep(t0, 1.0, k))
    mb.add(tube, col, alpha=nh.HORN_ALPHA)


def face_details(mb, L, surf):
    """Ears, horns, nostrils and the mouth line."""
    C = BOV
    s = L.s
    HL = s.head_len
    coat = q.colour_of(s, q.COAT)
    for sx in (-1, 1):
        if C.get("ear"):
            leaf_ear(mb, L, surf, sx, C["ear"], C.get("ear_col", coat))
        for H in C.get("horns", []):
            horn_path(mb, L, surf, sx, H)
    tip = C["HEAD"][-1][0]
    nr = C.get("nostril", 0.035) * HL
    nc = (0.03, 0.025, 0.022)
    for sx in (-1, 1):
        p, n = surf.hit(L.h(tip - 0.12, sx * C.get("nostril_s", 0.07), C.get("nostril_u", 0.0)),
                        L.F + Vector((sx * 0.6, 0, 0)))
        rot = _rot(n, L.U)
        mb.add(nh.ellipsoid(tuple(p - n * nr * 0.35), (nr * 0.55, nr * 0.35, nr * 1.1), subdivisions=2,
                            rotation=rot @ Matrix.Rotation(sx * 0.5, 3, 'Y')), nc)
    # mouth line: from the front of the lips back to the corner of the mouth
    mu = C.get("mouth_u", -0.10)
    for sx in (-1, 1):
        pts = []
        for i in range(7):
            t = tip - 0.06 - i * C.get("mouth_step", 0.035)
            p, n = surf.hit(L.h(t, 0, mu - 0.01 * i), (sx, 0, 0))
            pts.append(tuple(p - n * HL * 0.003))
        mb.add(nh.tube(pts, [HL * 0.008] * 6 + [HL * 0.003], sides=6), nc)


def install(cfg):
    BOV.clear()
    BOV.update(cfg)


# ------------------------------------------------------------------ Bos primigenius

FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = ("BosPrimigeniusFemale" if FEMALE else "BosPrimigenius") + ("Rest" if REST else "")

BLACK = (0.06, 0.05, 0.05)
RED = (0.38, 0.19, 0.10)          # cows: reddish-brown
COAT = RED if FEMALE else BLACK
DARKC = (0.20, 0.09, 0.05) if FEMALE else (0.03, 0.025, 0.025)
STRIPE = (0.62, 0.58, 0.50)       # the pale "eel stripe" of bulls
MUZZLE = (0.78, 0.74, 0.66)       # light muzzle ring (both sexes)
FORELOCK = (0.30, 0.20, 0.13)     # curly forehead hair between the horns, browner than the coat

# Head profile (t along the head axis from the occiput 0 to the lips 1, top / bottom above / below
# the axis and the half-width, all in head lengths), measured on side and front photos of Tauros /
# Heck-type cattle and the aurochs skull (long, narrow; flat forehead between the horn cores; orbits
# well behind the middle; deep cheek; broad muzzle): see the dossier.
AUROCHS_HEAD = [
    (-0.06, 0.10, -0.20, 0.15),
    (0.02, 0.17, -0.27, 0.20),
    (0.14, 0.19, -0.32, 0.22),
    (0.28, 0.18, -0.31, 0.235),
    (0.40, 0.165, -0.28, 0.21),
    (0.54, 0.14, -0.24, 0.175),
    (0.68, 0.12, -0.21, 0.155),
    (0.82, 0.115, -0.19, 0.152),
    (0.92, 0.115, -0.175, 0.16),
    (0.975, 0.10, -0.15, 0.155),
    (1.01, 0.07, -0.11, 0.135),
    (1.03, 0.02, -0.05, 0.09),
]

# Horn path (bull): ~80 cm long (~1.45 head lengths), out and up from the poll, then forward and in,
# then in and up (en.wikipedia "Aurochs", after van Vuure 2005; skulls with horn cores).
BULL_HORN = dict(root=(0.06, 0.15, 0.15), r0=0.095, r1=0.03, taper=0.9,
                 pts=[(0.20, 0.00, 0.04), (0.38, 0.10, 0.08), (0.50, 0.30, 0.14), (0.52, 0.50, 0.26),
                      (0.46, 0.60, 0.42), (0.39, 0.62, 0.58)],
                 color=(0.84, 0.79, 0.66), tip_color=(0.06, 0.05, 0.05), dark_from=0.62)
COW_HORN = dict(root=(0.06, 0.14, 0.15), r0=0.065, r1=0.022, taper=0.9,
                pts=[(0.14, 0.0, 0.08), (0.27, 0.06, 0.22), (0.33, 0.18, 0.40), (0.30, 0.26, 0.56),
                     (0.24, 0.27, 0.66)],
                color=(0.84, 0.79, 0.66), tip_color=(0.07, 0.06, 0.05), dark_from=0.60)


def coat_pattern(co, n, c, s):
    """Bull: the pale eel stripe along the spine from the withers to the tail; the forelock;
    darker lower legs. Cow: a darker head, neck and lower legs."""
    L = q.Layout(s)
    if not FEMALE and L.ys - 0.15 < co.y < L.yh + s.girth[0] * 0.8 and n.z > 0.55:
        w = 0.035
        if abs(co.x) < w:
            c = nh.lerp(c, STRIPE, 0.75 * (1 - abs(co.x) / w) * nh.smoothstep(0.55, 0.85, n.z))
    if co.z < s.leg_h * 0.55:
        c = nh.lerp(c, DARKC, 0.6 * nh.smoothstep(s.leg_h * 0.55, s.leg_h * 0.3, co.z))
    t, u, x, r = head_tu(co, s)
    if 0.0 < t < 0.36 and u > 0.12 and r < 0.4:   # curly forelock on the forehead between the horns
        c = nh.lerp(c, FORELOCK, 0.7 * nh.smoothstep(0.12, 0.17, u))
    if FEMALE and t > -0.6 and r < 0.6:
        c = nh.lerp(c, DARKC, 0.35)
    return c


def forelock(b, L):
    """The curly tuft of hair on the forehead between the horn bases."""
    HL = L.s.head_len
    R = Matrix((Vector((1, 0, 0)), L.F, L.U)).transposed()
    b.add(nh.ellipsoid(L.h(0.14, 0, 0.17), (HL * 0.13, HL * 0.12, HL * 0.05), subdivisions=3, rotation=R), FORELOCK)
    b.add(nh.ellipsoid(L.h(0.24, 0, 0.16), (HL * 0.09, HL * 0.10, HL * 0.035), subdivisions=3, rotation=R), FORELOCK)


def bull_body(b, L):
    """Bull: the muscled neck and shoulders - a crest of muscle from the poll to the high withers -
    and a short dewlap under the throat."""
    s = L.s
    gy, gz = s.girth
    n0, n1 = L.neck0, L.head0
    forelock(b, L)
    # brisket: the deep chest between and in front of the forelegs; the barrel bulging past the
    # shoulders and hips (seen from above the trunk is widest at the belly)
    b.add(nh.ellipsoid((0, L.ys - gy * 0.35, s.leg_f + gz * 0.55), (gy * 0.80, gy * 0.85, gz * 0.75), subdivisions=3), COAT)
    b.add(nh.ellipsoid((0, (L.ys + L.yh) * 0.5 + 0.05, L.axis_z(0) - gz * 0.05), (gy * 1.12, s.length * 0.42, gz * 0.98),
                       subdivisions=3), COAT)
    if FEMALE:
        return
    # withers and neck muscle: one long soft mass from the mid-neck back over the shoulders (a
    # builder hump ellipsoid left a fold where it met the neck)
    w0 = n0.lerp(n1, 0.35) + Vector((0, 0, s.neck_r[0] * 0.35))
    w1 = Vector((0, L.ys + 0.25, L.zf + gz * 0.55))
    d = (w1 - w0)
    rot = Matrix((Vector((1, 0, 0)), d.normalized(), Vector((1, 0, 0)).cross(d.normalized()))).transposed()
    b.add(nh.ellipsoid(tuple(w0.lerp(w1, 0.45)), (gy * 0.78, d.length * 0.62, gz * 0.62), subdivisions=4, rotation=rot), COAT)
    p = n0.lerp(n1, 0.45) - Vector((0, 0, s.neck_r[0] * 0.85))
    b.add(nh.ellipsoid(tuple(p), (s.neck_r[1] * 0.35, s.neck_len * 0.35, s.neck_r[0] * 0.45)), COAT)


FACE = dict(
    HEAD=AUROCHS_HEAD, eye_t=0.34, orbit=0.035, orbit_z=0.40, cheek=0.03, nares=0.015, flat=3.2, jaw_narrow=0.35,
    face=None, muzzle=MUZZLE, muzzle_from=0.84, nose_col=(0.22, 0.20, 0.19),
    ear=dict(at=(0.10, 0.20, 0.05), dir=(1.0, 0.30, -0.12), open=(0.0, -1.0, 0.25), len=0.36, wid=0.11, cup=0.04,
             inner=(0.42, 0.30, 0.24) if FEMALE else (0.20, 0.16, 0.14)),
    horns=[COW_HORN if FEMALE else BULL_HORN],
    nostril=0.045, nostril_s=0.08, nostril_u=0.02, mouth_u=-0.10, mouth_step=0.04,
    pattern=coat_pattern, body_extra=bull_body,
)

if FEMALE:
    SPEC = q.Spec(
        name=NAME,
        rest=REST,
        leg_f=0.72, leg_h=0.74, length=1.20, girth=(0.25, 0.33), belly=1.08,
        hump=0.05, hump_y=-0.40,
        leg_r=(0.080, 0.084), leg_taper=0.50, foot="hoof", foot_r=1.05, stride=0.13,
        neck_len=0.40, neck_angle=16, neck_r=(0.20, 0.13),
        head_len=0.50, head_r=(0.04, 0.04), snout_r=(0.025, 0.025), head_pitch=50, jaw=0.0,
        eye_t=0.34, eye_u=0.10 * 0.50 / 0.04, eye_r=0.021, ears="none",
        tail_len=0.75, tail_r=0.028, tail_tuft=0.045, tail_droop=0.95,
        coat=COAT, dark=DARKC, pale=(0.55, 0.35, 0.22), hoof_col=(0.10, 0.08, 0.07), countershade=0.25,
        pattern=face_paint, extra=head, extra_details=face_details,
        shag=0.004, voxel=0.020, max_tris=5600,
    )
else:
    SPEC = q.Spec(
        name=NAME,
        rest=REST,
        leg_f=0.78, leg_h=0.82, length=1.32, girth=(0.29, 0.40), belly=1.0,
        hump=0.0, hump_y=-0.46,
        leg_r=(0.097, 0.10), leg_taper=0.48, foot="hoof", foot_r=1.05, stride=0.14,
        neck_len=0.36, neck_angle=6, neck_r=(0.25, 0.22),
        head_len=0.62, head_r=(0.045, 0.045), snout_r=(0.025, 0.025), head_pitch=52, jaw=0.0,
        eye_t=0.34, eye_u=0.10 * 0.62 / 0.045, eye_r=0.023, ears="none",
        tail_len=0.85, tail_r=0.032, tail_tuft=0.055, tail_droop=0.95,
        coat=COAT, dark=DARKC, pale=(0.20, 0.18, 0.16), hoof_col=(0.10, 0.08, 0.07), countershade=0.2,
        pattern=face_paint, extra=head, extra_details=face_details,
        shag=0.004, voxel=0.022, max_tris=6200,
    )

if __name__ == "__main__":
    install(FACE)
    q.main(SPEC)
