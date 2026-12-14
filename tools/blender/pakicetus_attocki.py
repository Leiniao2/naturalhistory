"""
Procedural Pakicetus attocki (Pakistan, early Eocene, ~50 Ma) for map colonies. Built with nh_pal_quad.py.

One of the earliest whales, a wolf-sized land mammal about 1-2 m long that
waded in shallow streams. It had long slender legs with small hooves, a long thick
tail and a long, narrow snout, with its eyes set high on top of the head like a
crocodile's; the ear bones already show the thick, whale-like shell. Coat: brown
with a darker back (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pakicetus_attocki.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PakicetusAttocki.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

SPEC = q.Spec(
    name="PakicetusAttocki",
    # Thewissen et al. 2001 skeleton / restorations: a deep, stocky trunk on fairly slender legs
    # (trunk depth ~ leg length), short thick neck, big long head carried low, thick tapering tail
    length=0.74, shoulder=0.64, hip=0.68, width=0.16, depth=0.2, belly=1.06,
    fore_r=0.05, hind_r=0.066, shin=0.55, foot="hoof", foot_r=0.03, hock=0.55, stride=0.07,
    neck_len=0.2, neck_angle=14, neck_r=0.1,
    head_len=0.33, head_w=0.32, head_h=0.34, snout=0.95, snout_r=(0.32, 0.13), snout_flat=0.85, snout_tilt=6,
    muzzle="carnivore", jaw=0.95, jaw_r=0.18,
    ear=0.14, ear_shape="round", eye=0.07, eye_pos=(0.2, -0.2, 0.26), eye_up=True, nose_col=(0.1, 0.08, 0.07),
    tail_len=0.75, tail_r=0.07, tail_angle=-28, tail_curl=22,
    coat=(0.50, 0.38, 0.28), back=(0.36, 0.27, 0.20), pale=(0.85, 0.80, 0.70), pale_amt=0.9,
    muzzle_col=(0.24, 0.19, 0.16),
    voxel=0.0105, max_tris=12000, ground=(0.50, 0.46, 0.30),
)


def extra(b, L):
    """Fuller chest and neck base (the trunk read too narrow)."""
    P.brisket(b, L, drop=0.15, size=0.85)
    P.neck_fill(b, L)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)
