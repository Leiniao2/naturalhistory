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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402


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
    beak_col=(0.78, 0.70, 0.48), leg_col=(0.42, 0.37, 0.30), eye_r=0.022, shaggy=1.0,
    voxel=0.013, max_tris=14000,
)

if __name__ == "__main__":
    nb.main(SPEC)
