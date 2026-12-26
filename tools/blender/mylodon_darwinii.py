"""
Procedural Mylodon darwinii (Pleistocene of southernmost Patagonia) for map
colonies: a heavy ground sloth 3-4 m long and over a tonne, named for Charles
Darwin.

A bulky, barrel-bodied quadruped on short, massive legs, knuckle-walking on its
clawed forefeet with the great claws turned inward, a blunt, broad-muzzled head
on a short thick neck, small rounded ears and a short, heavy tail. Shaggy
brown coat flecked with small pale nodules (the bony ossicles embedded in its
hide). Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mylodon_darwinii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MylodonDarwinii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector, noise  # noqa: E402


def ossicles(co, n, c, s):
    """Small pale bony nodules speckled through the hide, sparser on the head and legs."""
    L = q.Layout(s)
    zc = L.axis_z(co.y)
    on_body = L.ys - 0.05 < co.y < L.yh + 0.1 and co.z > zc - s.girth[1] * 0.2
    if not on_body:
        return c
    v = noise.noise(Vector((co.x * 70, co.y * 70, co.z * 70)))
    if v > 0.55:
        return nh.lerp(c, s.pale, 0.6)
    return c


SPEC = q.Spec(
    name="MylodonDarwinii",
    leg_f=0.34, leg_h=0.36, length=0.98, girth=(0.30, 0.30), belly=1.12,
    leg_r=(0.105, 0.115), leg_taper=0.68, foot="knuckle", foot_r=1.25, stride=0.09,
    neck_len=0.22, neck_angle=14, neck_r=(0.20, 0.17),
    head_len=0.34, head_r=(0.115, 0.11), snout_r=(0.075, 0.07), head_pitch=24, jaw=1.2, cranium=0.95,
    eye_t=0.42, eye_u=0.48, eye_r=0.020,
    ears="round", ear_size=0.038,
    tail_len=0.42, tail_r=0.085, tail_droop=0.85,
    coat=(0.40, 0.31, 0.21), dark=(0.25, 0.19, 0.13), pale=(0.62, 0.55, 0.42), skin=(0.33, 0.27, 0.22),
    countershade=0.3, pattern=ossicles, shag=0.013, voxel=0.019, max_tris=9500,
)

if __name__ == "__main__":
    q.main(SPEC)
