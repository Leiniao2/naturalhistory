"""
Procedural Gastornis giganteus (formerly Diatryma; North America, late Paleocene
to early Eocene, ~56-45 Ma) for map colonies. Built with nh_pal_bird.py.

A giant flightless bird about 2 m tall and up to ~175 kg, a relative of ducks and
geese. Its enormous, deep, parrot-like beak on a big head and thick neck was once
thought to kill small horses, but bite mechanics, the lack of a hooked tip and
calcium isotopes suggest it mostly cracked seeds, nuts and tough plants. Tiny
vestigial wings, stout legs and a short tail. Plumage: shaggy dark brown with a
paler neck (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gastornis_giganteus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GastornisGiganteus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402


BEAK_SEAM = (0.30, 0.24, 0.14)
CLAW = (0.13, 0.11, 0.09)
SKIN = (0.20, 0.15, 0.11)


def deep_beak(b, s, bb):
    """Gastornis beak: enormous, nearly as deep as long, flat-sided; the ridge arches strongly
    from a tall base down to a blunt, unhooked point; the cutting edge is almost straight."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    top0 = bb.z + H * 0.5
    bot = bb.z - H * 0.5
    pts, radii = [], []
    n = 10
    for k in range(n + 1):
        u = k / n
        ridge = top0 - H * (0.86 * u ** 1.9)                  # convex culmen arching down to the tip
        edge = bot + H * 0.30 * u ** 1.4                       # the cutting edge rises a little to the tip
        r = max(s.voxel * 1.3, (ridge - edge) * 0.5)
        pts.append((0.0, bb.y - L * u, (ridge + edge) * 0.5))
        radii.append(r)
    b.add(nh.tube(pts, radii, sides=20, scale_xy=(W / H, 1.0)), s.beak_col)
    # detail on the horn: a raised ridge along the culmen, the gape line (a darker seam where the
    # jaws meet, running base to tip), and a nostril slit on each side near the base
    ridge_pts, gape = [], {-1: [], 1: []}
    for k in range(n + 1):
        u = k / n
        ridge = top0 - H * (0.86 * u ** 1.9)
        edge = bot + H * 0.30 * u ** 1.4
        r = max(s.voxel * 1.3, (ridge - edge) * 0.5)
        zc = (ridge + edge) * 0.5
        ridge_pts.append((0.0, bb.y - L * u, ridge + r * 0.04))
        zg = edge + (ridge - edge) * 0.30
        hw = r * (W / H) * 0.9
        for sx in (-1, 1):
            gape[sx].append((sx * hw, bb.y - L * u, zg))
    b.add(nh.tube(ridge_pts[1:-1], [0.011] * (n - 1), sides=8), s.beak_col)
    for sx in (-1, 1):
        b.add(nh.tube(gape[sx][:-1], [0.0075] * n, sides=6), BEAK_SEAM)
        b.add(nh.ellipsoid((sx * W * 0.45, bb.y - L * 0.2, top0 - H * 0.32), (0.014, 0.05, 0.016), subdivisions=2), BEAK_SEAM)


def eye(mb, e, sx, s, hc):
    """A big amber eye in a dark skin socket under a heavy brow, a black pupil with a bright spot."""
    r = s.eye_r
    e = Vector(e)
    out = Vector((sx, 0, 0))
    mb.add(nh.ellipsoid(tuple(e), (r * 1.3, r * 1.25, r * 1.2), subdivisions=2), SKIN)
    mb.add(nh.ellipsoid(tuple(e + out * r * 0.75), (r * 1.25,) * 3, subdivisions=2), (0.92, 0.66, 0.12))
    mb.add(nh.ellipsoid(tuple(e + out * r * 1.55 + Vector((0, -r * 0.1, 0))), (r * 0.62,) * 3, subdivisions=2), (0.03, 0.02, 0.02))
    mb.add(nh.ellipsoid(tuple(e + out * r * 2.0 + Vector((0, -r * 0.35, r * 0.4))), (r * 0.2,) * 3, subdivisions=1), (0.97, 0.95, 0.88))
    # the brow ridge over it, in the head's own plumage
    mb.add(nh.ellipsoid(tuple(e + Vector((sx * r * 0.1, -r * 0.1, r * 1.45))), (r * 1.3, r * 1.9, r * 0.55), subdivisions=2), s.head_col)


def details(b, s, bc):
    """Legs with knee joints, scutes down the shank, heel bumps and curved claws."""
    bx, by, bz = s.body
    for sx, stride in ((-1, -0.1), (1, 0.08)):
        hip = bc + Vector((sx * bx * 0.55, by * 0.05, -bz * 0.4))
        knee = hip + Vector((sx * 0.01, -0.02, -s.leg_len * 0.35))
        foot = Vector((sx * bx * 0.5, stride * s.leg_len, 0.0))
        ankle = foot + Vector((0, 0.03, s.leg_len * 0.2))
        shank = foot + Vector((0, 0, s.leg_r))
        r = s.leg_r
        b.add(nh.ellipsoid(tuple(knee), (r * 1.5, r * 1.6, r * 1.5), subdivisions=2), s.leg_col)   # the knee
        b.add(nh.ellipsoid(tuple(ankle + Vector((0, 0.02, 0.0))), (r * 1.25, r * 1.3, r * 1.2), subdivisions=2), s.leg_col)  # the heel
        for k in range(1, 9):                                    # scutes: broad plates down the front of the shank
            t = k / 9
            p = knee.lerp(ankle, t * 1.0) if t < 0.85 else ankle.lerp(shank, (t - 0.85) / 0.15)
            b.add(nh.ellipsoid(tuple(p + Vector((0, -r * 0.3, 0))), (r * 0.95, r * 1.0, 0.019), subdivisions=1), s.leg_col)
        for a in (-0.45, 0.0, 0.45):
            d = Vector((math.sin(a) * sx, -math.cos(a), 0))
            tip = foot + d * s.toe_len + Vector((0, 0, r * 0.35))
            for j in (0.35, 0.7):                                # toe knuckles
                b.add(nh.ellipsoid(tuple(foot + d * s.toe_len * j + Vector((0, 0, r * 0.5))), (r * 0.62,) * 3, subdivisions=1), s.leg_col)
            b.add(nh.tube([tuple(tip), tuple(tip + d * 0.045 + Vector((0, 0, -0.008))), tuple(tip + d * 0.075 + Vector((0, 0, -0.035)))],
                          [r * 0.42, r * 0.3, 0.007], sides=8), CLAW)


SPEC = nb.Spec(
    name="GastornisGiganteus",
    # ~2 m tall, 175-225 kg (Wikipedia; Witmer & Rose 1991): a huge head (skull ~40 cm) with a
    # beak about as deep as long, a short thick neck, a bulky body, vestigial wings, stout legs
    # with a short, thick tarsus and three broad toes
    body=(0.28, 0.44, 0.32), body_z=1.06, body_pitch=-16,
    neck_len=0.32, neck_r=0.16, neck_lean=20, head_r=0.2,
    beak_len=0.42, beak_h=0.46, beak_w=0.19, beak_hook=0.0, beak_fn=deep_beak,
    leg_len=0.8, leg_r=0.085, thigh_r=0.16, toe_len=0.2,
    wing=0.08, tail=0.12,
    plumage=(0.27, 0.21, 0.15), back=(0.20, 0.15, 0.11), head_col=(0.40, 0.33, 0.25),
    beak_col=(0.78, 0.70, 0.48), leg_col=(0.42, 0.37, 0.30), eye_r=0.04, eye_fn=eye, extra_fn=details,
    bare_cols=(BEAK_SEAM, CLAW), shaggy=1.0,
    voxel=0.013, max_tris=14000,
)

if __name__ == "__main__":
    nb.main(SPEC)
