"""
Procedural Didelphis marsupialis (living, Central and South America) for map
colonies: the common opossum, a cat-sized marsupial omnivore about 70 cm long
including its tail.

A low-slung, long-bodied animal with a pointed, whiskery snout, thin naked dark
ears, black "mask" around the eyes, grey-brown fur and a long, bare, gripping
tail. Short legs with grasping, spread toes. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/didelphis_marsupialis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DidelphisMarsupialis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


def mask_and_tail(co, n, c, s):
    """Dark mask around the eyes on an otherwise pale face, and a bare pinkish-grey tail."""
    c = q.pink_tail((0.55, 0.44, 0.40))(co, n, c, s)
    L = q.Layout(s)
    d = q.Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    if t > 0.55:
        c = q.nh.lerp(c, s.pale, 0.55)
    if 0.30 < t < 0.60 and abs(d.dot(q.Vector((1, 0, 0)))) > 0.01:
        u = d.dot(L.U) / s.head_len
        if 0.05 < u < 0.22:
            c = q.nh.lerp(c, s.dark, 0.8)
    return c


SPEC = q.Spec(
    name="DidelphisMarsupialis",
    leg_f=0.135, leg_h=0.13, length=0.44, girth=(0.08, 0.085), belly=1.08,
    leg_r=(0.024, 0.025), leg_taper=0.62, foot="plantigrade", foot_r=1.1, stride=0.06,
    neck_len=0.09, neck_angle=8, neck_r=(0.05, 0.048),
    head_len=0.20, head_r=(0.050, 0.046), snout_r=(0.024, 0.021), head_pitch=10, jaw=1.1,
    eye_t=0.46, eye_u=0.5, eye_r=0.015,
    ears="round", ear_size=0.040,
    tail_len=0.56, tail_r=0.017, tail_droop=0.45, tail_tuft=0.0,
    coat=(0.52, 0.48, 0.42), dark=(0.20, 0.17, 0.15), pale=(0.78, 0.75, 0.68), skin=(0.55, 0.45, 0.42),
    countershade=0.3, pattern=mask_and_tail, shag=0.008, voxel=0.0075, max_tris=6500,
)

if __name__ == "__main__":
    q.main(SPEC)
