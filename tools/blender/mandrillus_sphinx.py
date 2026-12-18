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
BLUE_PALE = (0.70, 0.80, 0.96)
VIOLET = (0.30, 0.24, 0.62)       # grooves between the ridges
BEARD = (0.95, 0.66, 0.12)
CHEEK = (0.86, 0.84, 0.74)        # pale cheek tufts
RUMP = (0.46, 0.40, 0.82)         # bare blue-violet rump
RUMP_PINK = (0.90, 0.38, 0.48)
SKIN_DARK = (0.12, 0.09, 0.08)
TOOTH = (0.95, 0.92, 0.82)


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
        # the red stripe down the ridge of the nose
        if abs(sd) < hw * 0.3 and top > 0.55:
            return RED
        # the ribbed blue cheek ridges on the sides of the muzzle, grooved violet along it
        if abs(nn.x) > 0.3 and u > -hh * 0.55 and t < 0.94:
            g = math.sin((u / max(hh, 1e-3)) * 9.0 + 0.6)
            col = nh.lerp(BLUE, BLUE_PALE, 0.35 * nh.smoothstep(0.0, 0.6, top))
            return nh.lerp(col, VIOLET, nh.smoothstep(0.45, 0.9, g))
        # yellow-orange beard under the jaw
        if u < -hh * 0.55:
            return BEARD if t < 0.86 else nh.lerp(NOSE, (0.55, 0.10, 0.14), 0.5)
    if on_head:
        # pale grey-white throat behind the beard
        if u < -0.14 and t > 0.05:
            return nh.lerp(CHEEK, FUR, 0.35)
        if abs(sd) > 0.22 and -0.1 < u < 0.15 and t < 0.32:
            return CHEEK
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
    # the paranasal ridges: three swollen ribs along each side of the muzzle
    for sx in (-1, 1):
        for k, uk in enumerate((0.42, 0.05, -0.32)):
            pts, rr = [], []
            for i in range(7):
                t = 0.42 + 0.48 * i / 6
                hw, hh = muzzle_half(t, s)
                pts.append(L.h(t, sx * hw * 0.92, hh * uk))
                rr.append(s.head_len * (0.022 - 0.006 * k) * math.sin(math.pi * (0.15 + 0.7 * i / 6)))
            b.add(nh.tube(pts, rr, sides=8), BLUE)
        # pale cheek tufts / sideburns
        b.add(nh.ellipsoid(L.h(0.1, sx * 0.26, -0.08), (0.035, 0.05, 0.05)), CHEEK)
    # heavy brow
    b.add(nh.tube([L.h(0.34, -0.15, 0.2), L.h(0.37, 0, 0.23), L.h(0.34, 0.15, 0.2)], [0.022, 0.026, 0.022], sides=8), FUR_DARK)
    # small crest of fur on the crown
    b.add(nh.ellipsoid(L.h(0.1, 0, 0.24), (0.03, 0.06, 0.025)), FUR)
    # yellow beard tuft under the chin
    b.add(nh.ellipsoid(L.h(0.5, 0, -0.19), (0.03, 0.05, 0.024)), BEARD)
    # stubby tail held up over the rump
    root = Vector((0, L.yh + s.girth[0] * 0.8, L.zh + s.girth[1] * 0.45))
    b.add(nh.tube([tuple(root), tuple(root + Vector((0, 0.035, 0.05))), tuple(root + Vector((0, 0.045, 0.085)))],
                  [0.022, 0.018, 0.0], sides=8), FUR)
    # the swollen rump pads
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.045, L.yh + s.girth[0] * 0.8, L.zh - s.girth[1] * 0.1), (0.05, 0.03, 0.06)), RUMP)


def extra_details(mb, L, surf):
    s = L.s
    # long canines showing at the corners of the lips
    for sx in (-1, 1):
        root = Vector(L.h(0.84, sx * 0.08, -0.13))
        mb.add(nh.tube([tuple(root), tuple(root + Vector((0, -0.004, -0.032)))], [0.007, 0.0], sides=6), TOOTH,
               alpha=nh.IVORY_ALPHA)
    # nostrils
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(L.h(1.03, sx * 0.03, 0.0), (0.008, 0.006, 0.006), subdivisions=1), SKIN_DARK)


SPEC = q.Spec(
    name=NAME,
    leg_f=0.36, leg_h=0.34, length=0.46, girth=(0.13, 0.15), belly=1.0,
    leg_r=(0.052, 0.058), leg_taper=0.68, foot="plantigrade", stride=0.12,
    neck_len=0.07, neck_angle=26, neck_r=(0.11, 0.09),
    head_len=0.32, head_r=(0.082, 0.078), snout_r=(0.042, 0.04), head_pitch=24, cranium=1.0, jaw=1.1,
    eye_t=0.33, eye_u=0.55, eye_r=0.014,
    ears="round", ear_size=0.026,
    tail_len=0.0,
    coat=FUR, dark=FUR_DARK, pale=BELLY, leg_col=LIMB, skin=FUR_DARK,
    countershade=0.55, pattern=pattern, shag=0.007,
    voxel=0.010, max_tris=7000,
    extra=extra, extra_details=extra_details,
)

if __name__ == "__main__":
    q.main(SPEC, ground=(0.36, 0.40, 0.24), views=((35, 20), (-90, 5), (-25, 8)))
