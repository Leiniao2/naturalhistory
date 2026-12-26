"""
Procedural Astrapotherium magnum (Early Miocene of Patagonia) for map colonies: a
hippo-sized, semi-aquatic South American hoofed mammal (Astrapotheria) with no
living kin, about 2.5 m long.

A heavy, barrel-bodied grazer on short, thick, pillar-like legs, with a short neck,
a broad, deep-jawed head and short, forward-and-down-pointing tusks (the upper
canines) either side of a short, mobile upper lip. Short ears, a stubby tail.
Smooth, bare, grey-brown hide like a hippo's, darker on the back. Built with
nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/astrapotherium_magnum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AstrapotheriumMagnum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


def hide_sheen(co, n, c, s):
    """Smooth, bare hide: darker over the back, paler and smoother on the belly, like a hippo."""
    L = q.Layout(s)
    zc = L.axis_z(co.y)
    k = q.nh.smoothstep(zc - s.girth[1] * 0.1, zc + s.girth[1] * 1.1, co.z)
    return q.nh.lerp(c, s.dark, 0.35 * k)


SPEC = q.Spec(
    name="AstrapotheriumMagnum",
    leg_f=0.30, leg_h=0.28, length=1.05, girth=(0.34, 0.32), belly=1.18, hump=0.0,
    leg_r=(0.095, 0.10), leg_taper=0.80, foot="pillar", foot_r=1.25, stride=0.07,
    neck_len=0.18, neck_angle=4, neck_r=(0.22, 0.22),
    head_len=0.44, head_r=(0.18, 0.165), snout_r=(0.12, 0.10), head_pitch=10, jaw=1.35, cranium=1.05,
    eye_t=0.34, eye_u=0.55, eye_r=0.026,
    ears="round", ear_size=0.032,
    tail_len=0.16, tail_r=0.04, tail_droop=0.75,
    lips=0.05,
    tusks=[dict(t=0.90, s=sx * 0.075, u=-0.09, dir=(sx * 0.25, -0.55, -1.0), len=0.16, r=0.030, tip=0.010,
                bend=(sx * 0.1, 0.1, 0.0), color=(0.88, 0.84, 0.72), tip_color=(0.72, 0.66, 0.52))
           for sx in (-1, 1)],
    coat=(0.40, 0.35, 0.30), dark=(0.26, 0.22, 0.18), pale=(0.56, 0.50, 0.42), skin=(0.34, 0.29, 0.25),
    countershade=0.35, pattern=hide_sheen, shag=0.0, voxel=0.019, max_tris=9000,
)

if __name__ == "__main__":
    q.main(SPEC)
