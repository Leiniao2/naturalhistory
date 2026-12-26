"""
Procedural Discokeryx xiezhi (early-middle Miocene of the Junggar Basin,
China), the most extreme headbutting giraffoid known, for map colonies.

A sheep-sized, stocky tank build on nh_neo_quad.py's generic quadruped: a
thick domed forehead (the >2.5 cm skull roof) and a single flat, disc-shaped
ossicone on top, added as extra fused parts rather than through the generic
tube-shaped horn mechanism (a flat disc, not a horn, sits on the head).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/discokeryx_xiezhi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DiscokeryxXiezhi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def dome_and_disc(b, L):
    """A thick bony dome over the forehead, topped by a single flat disc ossicone."""
    s = L.s
    HL = s.head_len
    bone = (0.62, 0.56, 0.46)
    # the thickened skull roof: a broad, low dome fused over the forehead (u is a fraction of
    # head_len, so keep it small -- a few tenths of head_r[1]/head_len, not of head_len itself)
    b.add(nh.ellipsoid(L.h(0.20, 0, 0.20), (0.095 * HL, 0.16 * HL, 0.075 * HL), subdivisions=3), s.coat)
    # the single flat disc ossicone, centred on top of the dome, squashed almost flat
    centre = L.h(0.16, 0, 0.34)
    b.add(nh.ellipsoid(centre, (0.095 * HL, 0.10 * HL, 0.028 * HL), subdivisions=3), bone)
    b.add(nh.ellipsoid(L.h(0.12, 0, 0.40), (0.070 * HL, 0.070 * HL, 0.022 * HL), subdivisions=2), bone)


SPEC = q.Spec(
    name="DiscokeryxXiezhi",
    leg_f=0.40, leg_h=0.42, length=0.56, girth=(0.135, 0.155),
    leg_r=(0.038, 0.041), leg_taper=0.6, foot="hoof", stride=0.08,
    neck_len=0.26, neck_angle=18, neck_r=(0.10, 0.082),
    head_len=0.26, head_r=(0.062, 0.06), snout_r=(0.036, 0.038), head_pitch=35, jaw=1.1, cranium=1.15,
    eye_t=0.37, eye_u=0.24, eye_r=0.013, ears="point", ear_size=0.065,
    tail_len=0.16, tail_r=0.013, tail_tuft=0.014, tail_droop=0.7,
    coat=(0.56, 0.45, 0.33), dark=(0.37, 0.29, 0.20), pale=(0.80, 0.74, 0.62),
    hoof_col=(0.19, 0.16, 0.13), countershade=0.45, voxel=0.0085, max_tris=4200,
    extra=dome_and_disc,
)

if __name__ == "__main__":
    q.main(SPEC)
