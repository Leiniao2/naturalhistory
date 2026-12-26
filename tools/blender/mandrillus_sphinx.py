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

Usage:
  blender --background --python tools/blender/mandrillus_sphinx.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mandrill.fbx
Faces -Y, pivot on the ground.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

NAME = "Mandrill"
FUR = (0.38, 0.32, 0.16)          # olive-brown
FUR_DARK = (0.22, 0.19, 0.11)
FUR_GOLD = (0.62, 0.52, 0.24)     # yellow grizzle
BELLY = (0.82, 0.78, 0.66)
LIMB = (0.30, 0.29, 0.25)         # greyer forearms and shins
RED = (0.88, 0.07, 0.08)
NOSE = (0.92, 0.18, 0.20)
BLUE = (0.42, 0.62, 0.92)         # paranasal ridges
BLUE_PALE = (0.80, 0.86, 0.98)
VIOLET = (0.22, 0.30, 0.70)       # blue grooves between the ridges
BEARD = (0.95, 0.66, 0.12)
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


def muzzle_half(t, s):
    """Approximate half-width / half-height of the muzzle (head lengths) at t."""
    hr, sr = s.head_r, s.snout_r
    k = max(0.0, min(1.0, (t - 0.18) / 0.79))
    return (hr[0] * (1 - k) + sr[0] * k) / s.head_len, (hr[1] * (1 - k) + sr[1] * k) / s.head_len


def pattern(co, n, c, s):
    L = q.Layout(s)
    p = Vector(co)
    nn = Vector(n)
    t, sd, u = head_coords(p, L)
    on_head = -0.25 < t < 1.12 and abs(sd) < 0.5 and -0.6 < u < 0.6
    if on_head and t > 0.36:
        hw, hh = muzzle_half(t, s)
        top = nn.dot(L.U)
        # scarlet nose tip and lips
        if t > 0.93:
            return NOSE if u > -hh * 0.6 else nh.lerp(NOSE, (0.55, 0.10, 0.14), 0.5)
        # the brow and forehead above the muzzle stay dark
        if u > hh * 1.15 and t < 0.5:
            return FUR_DARK
        # the red stripe down the ridge of the nose
        if abs(sd) < hw * 0.22 and top > 0.6:
            return RED
        # the ribbed blue cheek ridges on the sides of the muzzle, grooved violet along it
        if abs(nn.x) > 0.3 and u > -hh * 0.55 and t < 0.94:
            # pale ribs (the fused tubes, at u = 0.6, 0.3, 0, -0.3 half-heights) with blue grooves between
            g = math.cos((u / max(hh, 1e-3) - 0.6) * math.tau / 0.3)
            col = nh.lerp(BLUE_PALE, BLUE, 0.25 * nh.smoothstep(0.6, 0.0, top))
            return nh.lerp(col, VIOLET, 0.85 * nh.smoothstep(-0.2, -0.75, g))
        # yellow-orange beard under the jaw
        if u < -hh * 0.55 and abs(sd) < hw * 0.7:
            return BEARD if t < 0.86 else nh.lerp(NOSE, (0.55, 0.10, 0.14), 0.5)
    if on_head:
        # pale grey-white throat behind the beard
        if u < -0.14 and t > 0.05:
            return nh.lerp(CHEEK, FUR, 0.35)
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
                t = 0.40 + 0.50 * i / 7
                hw, hh = muzzle_half(t, s)
                pts.append(L.h(t, sx * hw * 0.95, hh * uk))
                rr.append(s.head_len * rk_ * math.sin(math.pi * (0.12 + 0.76 * i / 7)))
            b.add(nh.tube(pts, rr, sides=10), BLUE_PALE)
        # sideburns: a little paler fur at the back of the cheeks
        b.add(nh.ellipsoid(L.h(0.12, sx * 0.24, -0.06), (0.024 * k_, 0.034 * k_, 0.034 * k_)), CHEEK)
    # the broad nose pad at the tip of the muzzle (scarlet in the male, dull in the female)
    hw, hh = muzzle_half(0.98, s)
    b.add(nh.ellipsoid(L.h(0.97, 0, hh * 0.15), (hw * s.head_len * 1.05, hh * s.head_len * 0.55, hh * s.head_len * 0.95)), NOSE)
    # heavy brow ridge over deep-set eyes
    b.add(nh.tube([L.h(0.30, -0.16, 0.24), L.h(0.35, -0.08, 0.29), L.h(0.36, 0, 0.29), L.h(0.35, 0.08, 0.29), L.h(0.30, 0.16, 0.24)],
                  [0.016 * k_, 0.022 * k_, 0.021 * k_, 0.022 * k_, 0.016 * k_], sides=10), FUR_DARK)
    if not FEMALE:
        # small crest of fur on the crown
        b.add(nh.ellipsoid(L.h(0.05, 0, 0.24), (0.022, 0.045, 0.018)), FUR)
    # yellow-orange beard under the chin (smaller in the female)
    b.add(nh.ellipsoid(L.h(0.45, 0, -0.17), (0.034 * k_, 0.06 * k_, 0.028 * k_) if not FEMALE else (0.022, 0.035, 0.016)), BEARD)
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
        o = Vector(L.h(0.26, sx * 0.075, 0.20))
        p, n = surf.hit(o, Vector((sx * 0.3, -1.0, 0.12)).normalized())
        if p is not None:
            q.set_eye(mb, p - n * 0.004 * FS, n, 0.0105 * FS, FUR_DARK, Vector((0, -1, 0)), iris=(0.62, 0.36, 0.08))
    if not FEMALE:
        # long canines showing at the corners of the lips
        for sx in (-1, 1):
            root = Vector(L.h(0.84, sx * 0.08, -0.15))
            mb.add(nh.tube([tuple(root), tuple(root + Vector((0, -0.004, -0.03)))], [0.006, 0.0], sides=6), TOOTH,
                   alpha=nh.IVORY_ALPHA)
    # nostrils: two slits in the front of the nose pad
    hw, hh = muzzle_half(0.98, s)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(L.h(1.0, sx * hw * 0.35, hh * 0.05), (0.009 * FS, 0.005 * FS, 0.006 * FS), subdivisions=1), SKIN_DARK)


FEMALE = "--female" in sys.argv     # femaleModel: about half the male's mass (~12 vs ~25 kg)
FS = 0.80 if FEMALE else 1.0
          # linear scale of the female, drawn beside the male

SPEC = q.Spec(
    name="MandrillFemale" if FEMALE else NAME,
    leg_f=0.33 * FS, leg_h=0.32 * FS, length=0.40 * FS, girth=(0.15 * FS, 0.165 * FS), belly=1.05,
    leg_r=(0.056 * FS, 0.06 * FS), leg_taper=0.66, foot="plantigrade", stride=0.12 * FS,
    neck_len=0.07 * FS, neck_angle=34, neck_r=(0.12 * FS, 0.10 * FS),
    head_len=(0.21 if FEMALE else 0.245) * FS, head_r=(0.085 * FS, 0.078 * FS),
    snout_r=((0.042 if FEMALE else 0.058) * FS, (0.042 if FEMALE else 0.052) * FS), head_pitch=50, cranium=1.05, jaw=1.15,
    eye_t=0.15, eye_u=0.0, eye_r=0.0004,  # hidden inside: real eyes in extra_details
    ears="round", ear_size=0.022 * FS,
    tail_len=0.0,
    coat=FUR, dark=FUR_DARK, pale=BELLY, leg_col=LIMB, skin=FUR_DARK,
    countershade=0.55, pattern=pattern, shag=0.006 * FS,
    voxel=0.0085 * FS, max_tris=7200,
    extra=extra, extra_details=extra_details,
)

if __name__ == "__main__":
    q.main(SPEC, ground=(0.36, 0.40, 0.24), views=((35, 20), (-90, 5), (-25, 8)))
