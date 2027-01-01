"""
Procedural mandrill (Mandrillus sphinx), an adult male walking on all fours, for map colonies.

The largest monkey: a heavy, short-tailed, baboon-like body about 80 cm long with long, strong
limbs, olive-brown fur grizzled with yellow above, a whitish belly and inner limbs, greyer
forearms and shins. Its long muzzle is the famous face: a bright red stripe down the ridge of
the nose to the scarlet nostrils and lips, and on each side a swollen, ribbed cheek ridge of
bare skin in pale blue to violet, with deep grooves running along it. A yellow-orange beard
under the chin, pale cheek tufts, a small crest of fur on the crown, close-set amber eyes under
a heavy brow, and long canines. Behind, a stubby upright tail over a rump of bare blue-violet
skin flushing pink and red round the sitting pads. Built with nh_neo_quad.

--rest: the lying-down pose (MandrillRest.fbx / MandrillFemaleRest.fbx, species.json restModel /
femaleRestModel) - nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py
for the mechanism); this script's own head/rump/tail (q.neck_head=mandrill_neck_head, extra) are
placed through nh_neo_quad's own Layout, so they settle down with the rest of the body with no
separate change.

Usage:
  blender --background --python tools/blender/mandrillus_sphinx.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/Mandrill.fbx (--rest: …Rest.fbx)
Faces -Y, pivot on the ground.
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = "Mandrill"
FUR = (0.38, 0.32, 0.16)          # olive-brown
FUR_DARK = (0.22, 0.19, 0.11)
FUR_GOLD = (0.62, 0.52, 0.24)     # yellow grizzle
BELLY = (0.62, 0.58, 0.48)
LIMB = (0.30, 0.29, 0.25)         # greyer forearms and shins
RED = (0.88, 0.07, 0.08)
NOSE = (0.92, 0.18, 0.20)
BLUE = (0.28, 0.45, 0.86)         # paranasal ridges
BLUE_PALE = (0.58, 0.70, 0.95)
VIOLET = (0.22, 0.30, 0.70)       # blue grooves between the ridges
BEARD = (0.82, 0.56, 0.16)
CHEEK = (0.70, 0.68, 0.56)        # paler sideburns
RUMP = (0.46, 0.40, 0.82)         # bare blue-violet rump
RUMP_PINK = (0.90, 0.38, 0.48)
SKIN_DARK = (0.12, 0.09, 0.08)
TOOTH = (0.95, 0.92, 0.82)
FEMALE = "--female" in sys.argv
if FEMALE:  # the female's face: dull blue-grey ribs, dark muzzle, a pinkish-grey nose, small rump
    RED = (0.20, 0.17, 0.20)
    NOSE = (0.40, 0.24, 0.28)
    BLUE = (0.26, 0.31, 0.44)
    BLUE_PALE = (0.36, 0.40, 0.52)
    VIOLET = (0.13, 0.13, 0.20)
    BEARD = (0.82, 0.58, 0.22)
    RUMP = (0.42, 0.36, 0.52)
    RUMP_PINK = (0.62, 0.40, 0.44)


def head_coords(p, L):
    """(t along the head axis, sideways, up) of point p in head lengths."""
    s = L.s
    d = Vector(p) - L.hb
    return d.dot(L.F) / s.head_len, d.x / s.head_len, d.dot(L.U) / s.head_len


# Head profile in head lengths along the pitched head axis: (t, half-width, half-height up, half-height down).
# From male face photos (front, three-quarter and side): a rounded furry cranium widest at the cheeks, a heavy
# brow bar at t ~0.27 with the close-set eyes deep under it, then the long, deep, flat-sided muzzle (about
# 0.6 of the head) that hardly tapers, swollen at the sides by the ribbed paranasal ridges, ending in a broad,
# blunt nose pad.
HEAD = [
    (-0.100, 0.150, 0.150, 0.143),
    (0.000, 0.290, 0.330, 0.242),
    (0.120, 0.330, 0.345, 0.275),
    (0.220, 0.300, 0.300, 0.270),
    (0.300, 0.260, 0.245, 0.235),
    (0.364, 0.245, 0.200, 0.200),
    (0.476, 0.235, 0.170, 0.172),
    (0.588, 0.222, 0.157, 0.156),
    (0.692, 0.205, 0.146, 0.140),
    (0.756, 0.190, 0.138, 0.130),
    (0.796, 0.165, 0.120, 0.110),
    (0.820, 0.110, 0.075, 0.070),
    (0.832, 0.030, 0.020, 0.020),
]
if FEMALE:  # shorter, narrower muzzle with lower ridges
    HEAD = [(t if t < 0.3 else 0.3 + (t - 0.3) * 0.88, w * (0.82 if t >= 0.3 else 1.0), u, d) for t, w, u, d in HEAD]

TIP = HEAD[-1][0]   # the front of the nose pad (head lengths)


def _head_row(t):
    for a, b_ in zip(HEAD, HEAD[1:]):
        if a[0] <= t <= b_[0]:
            k = (t - a[0]) / (b_[0] - a[0])
            return tuple(x + (y - x) * k for x, y in zip(a[1:], b_[1:]))
    return HEAD[0][1:] if t < HEAD[0][0] else HEAD[-1][1:]


def muzzle_half(t, s):
    """Half-width / half-height of the muzzle (head lengths) at t."""
    w, up, dn = _head_row(t)
    return w, (up + dn) * 0.5


def lofted_head(L, sides=32):
    s = L.s
    HL = s.head_len
    rows = []
    for (a, b_) in zip(HEAD, HEAD[1:]):
        for k in range(3):
            t = a[0] + (b_[0] - a[0]) * k / 3
            rows.append((t,) + _head_row(t))
    rows.append(HEAD[-1])
    bm = bmesh.new()
    rings = []
    for t, w, up, dn in rows:
        muz = nh.smoothstep(0.26, 0.40, t)
        e = 2.0 / (2.0 + 0.6 * muz)             # flatter-sided, squarer muzzle
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            x = math.copysign(abs(ca) ** e, ca)
            z = math.copysign(abs(sa) ** e, sa)
            ww = w * (1.0 - 0.28 * muz * max(0.0, z) ** 2)   # narrower nasal ridge on top
            zz = z * (up if z > 0 else dn)
            ring.append(bm.verts.new(Vector(L.h(t, x * ww, zz))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def mandrill_neck_head(b, L):
    """Thick neck and this script's lofted primate head (replaces the builder's ellipsoid head and tube
    snout for this process only): rounded cranium, brow bar, long flat-sided muzzle, deep lower jaw, small
    round ears half hidden in the fur."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14, scale_xy=(0.9, 1.0)), c)
    b.add(lofted_head(L), c)
    HL = s.head_len
    # deep lower jaw under the muzzle (carries the beard)
    b.add(nh.tube([L.h(0.12, 0, -0.17), L.h(0.44, 0, -0.16), L.h(0.70, 0, -0.11)],
                  [0.13 * HL, 0.10 * HL, 0.075 * HL], sides=14, scale_xy=(1.15, 1.0)), c)
    # small rounded ears, low on the side of the cranium, mostly in the fur
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.06, sx * 0.235, 0.10), (0.018 * FS, 0.012 * FS, 0.024 * FS)), c)


def pattern(co, n, c, s):
    L = q.Layout(s)
    p = Vector(co)
    nn = Vector(n)
    t, sd, u = head_coords(p, L)
    on_head = -0.25 < t < 1.12 and abs(sd) < 0.5 and -0.6 < u < 0.6
    if on_head and 0.215 < t <= 0.36 and 0.12 < u < 0.29 and abs(sd) < 0.25 and not (t > 0.30 and abs(sd) < 0.045):
        # dark, bare skin round the eyes under the brow
        return SKIN_DARK
    if on_head and t > 0.33 and u > -0.30 and t < TIP + 0.06:
        hw, hh = muzzle_half(t, s)
        x = abs(sd) / max(hw, 1e-3)
        # scarlet nose pad and lips at the tip
        if t > TIP - 0.054:
            return NOSE if u > -hh * 0.55 else nh.lerp(NOSE, (0.55, 0.10, 0.14), 0.5)
        # the red stripe down the ridge of the nose, widening toward the nose pad
        if u > hh * 0.25 and x < 0.17 + 0.25 * nh.smoothstep(TIP - 0.25, TIP - 0.054, t):
            return RED
        # the ribbed blue paranasal ridges on the sides: pale ribs, violet-blue grooves between them
        if u > -hh * 0.62:
            g = math.cos((u / max(hh, 1e-3) - 0.6) * math.tau / 0.3)
            col = nh.lerp(BLUE_PALE, BLUE, 0.35 * nh.smoothstep(0.3, -0.5, u / max(hh, 1e-3)))
            return nh.lerp(col, VIOLET, 0.75 * nh.smoothstep(-0.2, -0.75, g))
        # dark lips, then the yellow-orange beard under the jaw
        if u > -hh * 0.80:
            return (0.30, 0.10, 0.12) if not FEMALE else (0.16, 0.12, 0.12)
        return nh.lerp(BEARD, CHEEK, 0.35) if abs(sd) < 0.12 else nh.lerp(CHEEK, FUR, 0.3)
    if on_head:
        # pale grey-white throat behind the beard
        if u < -0.14 and t > 0.05:
            return nh.lerp(CHEEK, FUR, 0.65)
        if abs(sd) > 0.26 and -0.1 < u < 0.05 and t < 0.2:
            return nh.lerp(CHEEK, FUR, 0.4)
        # crown and the small crest: olive with a golden grizzle
        g = noise.noise(p * 90.0)
        return nh.lerp(FUR, FUR_GOLD, 0.45 + 0.3 * g) if u > 0.1 else nh.lerp(FUR, FUR_DARK, 0.3)
    # rump: bare blue-violet skin, pink-red round the sitting pads
    rump_c = Vector((0, L.yh + s.girth[0] * 0.75, L.zh - s.girth[1] * 0.05))
    dr = p - rump_c
    if dr.length < 0.16 and nn.y > -0.1:
        k = nh.smoothstep(0.16, 0.1, dr.length)
        col = nh.lerp(RUMP, RUMP_PINK, nh.smoothstep(0.06, 0.025, Vector((abs(dr.x) - 0.035, 0, dr.z + 0.02)).length))
        return nh.lerp(c, col, k)
    # greyer lower limbs
    if p.z < min(s.leg_f, s.leg_h) * 0.75:
        c = nh.lerp(c, LIMB, 0.75)
    # golden-grizzled olive fur
    g = noise.noise(p * 70.0) + 0.5 * noise.noise(p * 150.0)
    return nh.lerp(c, FUR_GOLD if g > 0 else FUR_DARK, min(0.45, abs(g) * 0.55))


def extra(b, L):
    s = L.s
    k_ = FS
    # the paranasal ridges: swollen ribs along each side of the muzzle, broad in the male, low in the female
    ribs = ((0.6, 0.024), (0.3, 0.024), (0.0, 0.021), (-0.3, 0.017)) if not FEMALE else ((0.45, 0.016), (0.15, 0.015), (-0.15, 0.012))
    for sx in (-1, 1):
        for uk, rk_ in ribs:
            pts, rr = [], []
            for i in range(8):
                t = 0.34 + (TIP - 0.43) * i / 7
                hw, hh = muzzle_half(t, s)
                pts.append(L.h(t, sx * hw * 0.95, hh * uk))
                rr.append(s.head_len * rk_ * math.sin(math.pi * (0.12 + 0.76 * i / 7)))
            b.add(nh.tube(pts, rr, sides=10), BLUE_PALE)
        # sideburns: a little paler fur at the back of the cheeks
        b.add(nh.ellipsoid(L.h(0.12, sx * 0.24, -0.06), (0.024 * k_, 0.034 * k_, 0.034 * k_)), CHEEK)
    # the broad nose pad at the tip of the muzzle (scarlet in the male, dull in the female)
    hw, hh = muzzle_half(TIP - 0.032, s)
    b.add(nh.ellipsoid(L.h(TIP - 0.022, 0, hh * 0.15), (hw * s.head_len * 1.05, hh * s.head_len * 0.55, hh * s.head_len * 0.95)), NOSE)
    # heavy brow ridge over deep-set eyes
    b.add(nh.tube([L.h(0.19, -0.22, 0.25), L.h(0.215, -0.10, 0.29), L.h(0.22, 0, 0.285), L.h(0.215, 0.10, 0.29), L.h(0.19, 0.22, 0.25)],
                  [0.009 * k_, 0.013 * k_, 0.012 * k_, 0.013 * k_, 0.009 * k_], sides=10), FUR_DARK)
    # yellow-orange beard under the chin (smaller in the female)
    b.add(nh.ellipsoid(L.h(0.45, 0, -0.17), (0.030 * k_, 0.05 * k_, 0.022 * k_) if not FEMALE else (0.022, 0.035, 0.016)), BEARD)
    # stubby tail held up over the rump
    root = Vector((0, L.yh + s.girth[0] * 0.8, L.zh + s.girth[1] * 0.45))
    b.add(nh.tube([tuple(root), tuple(root + Vector((0, 0.035, 0.05)) * k_), tuple(root + Vector((0, 0.045, 0.085)) * k_)],
                  [0.022 * k_, 0.018 * k_, 0.0], sides=8), FUR)
    # the swollen rump pads
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.042 * k_, L.yh + s.girth[0] * 0.8, L.zh - s.girth[1] * 0.1),
                           (0.042 * k_, 0.026 * k_, 0.05 * k_)), RUMP)


def extra_details(mb, L, surf):
    s = L.s
    # close-set, forward-facing eyes deep under the brow (the builder's side eyes are hidden)
    for sx in (-1, 1):
        # on the steep front of the cranium, right above the root of the muzzle
        o = Vector(L.h(0.232, sx * 0.09, 0.0))
        p, n = surf.hit(o, (L.U * 1.0 + L.F * 0.55 + Vector((sx * 0.30, 0, 0))).normalized())
        if p is not None:
            q.set_eye(mb, p - n * 0.005 * FS, n, 0.015 * FS, FUR_DARK, Vector((0, -1, 0)), iris=(0.62, 0.36, 0.08))
    if not FEMALE:
        # long canines showing at the corners of the lips
        for sx in (-1, 1):
            root = Vector(L.h(TIP - 0.15, sx * 0.10, -0.15))
            mb.add(nh.tube([tuple(root), tuple(root + Vector((0, -0.004, -0.03)))], [0.006, 0.0], sides=6), TOOTH,
                   alpha=nh.IVORY_ALPHA)
    # nostrils: two slits in the front of the nose pad
    hw, hh = muzzle_half(TIP - 0.032, s)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(L.h(TIP + 0.013, sx * hw * 0.35, hh * 0.05), (0.009 * FS, 0.005 * FS, 0.006 * FS), subdivisions=1), SKIN_DARK)


FEMALE = "--female" in sys.argv     # femaleModel: about half the male's mass (~12 vs ~25 kg)
FS = 0.80 if FEMALE else 1.0
          # linear scale of the female, drawn beside the male

SPEC = q.Spec(
    name=("MandrillFemaleRest" if REST else "MandrillFemale") if FEMALE else ("MandrillRest" if REST else NAME),
    rest=REST,
    leg_f=0.33 * FS, leg_h=0.32 * FS, length=0.40 * FS, girth=(0.15 * FS, 0.165 * FS), belly=1.05,
    leg_r=(0.056 * FS, 0.06 * FS), leg_taper=0.66, foot="plantigrade", stride=0.12 * FS,
    neck_len=0.07 * FS, neck_angle=34, neck_r=(0.12 * FS, 0.10 * FS),
    head_len=(0.21 if FEMALE else 0.245) * FS, head_r=(0.085 * FS, 0.078 * FS),
    snout_r=((0.042 if FEMALE else 0.058) * FS, (0.042 if FEMALE else 0.052) * FS), head_pitch=38, cranium=1.05, jaw=1.15,
    eye_t=0.15, eye_u=0.0, eye_r=0.0004,  # hidden inside: real eyes in extra_details
    ears="round", ear_size=0.022 * FS,
    tail_len=0.0,
    coat=FUR, dark=FUR_DARK, pale=BELLY, leg_col=LIMB, skin=FUR_DARK,
    countershade=0.25, pattern=pattern, shag=0.006 * FS,
    voxel=0.0075 * FS, max_tris=7400,
    extra=extra, extra_details=extra_details,
)

q.neck_head = mandrill_neck_head   # this process only; the shared builder is unchanged

if __name__ == "__main__":
    q.main(SPEC, ground=(0.36, 0.40, 0.24), views=((35, 20), (-90, 5), (-25, 8)))
