"""
Procedural Myrmecophaga tridactyla (living, Central and South America) for
map colonies: the giant anteater, up to about 2 m long including its bushy
tail.

A long-bodied, short-legged animal with an extremely elongated, narrow,
tube-like snout and no visible jaw, small rounded ears, a huge bushy tail,
and powerful clawed forefeet it walks on the knuckles of to keep the claws
sharp. Grizzled grey fur with the species' signature: a black, white-edged
diagonal stripe running back from the throat across the shoulder. Built with
nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/myrmecophaga_tridactyla.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MyrmecophagaTridactyla.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

STRIPE = (0.08, 0.07, 0.065)
STRIPE_EDGE = (0.86, 0.84, 0.78)


def shoulder_stripe(co, n, c, s):
    """A black, white-edged diagonal band running back and up from the throat across the
    shoulder, as on the real animal (the single most recognisable field mark)."""
    L = q.Layout(s)
    # diagonal coordinate: large along -y (forward) and +z (up) together
    diag = -co.y * 0.72 + co.z * 0.9
    band = s.length * 0.62
    k = q.nh.smoothstep(band - 0.05, band, diag) * q.nh.smoothstep(band + 0.34, band + 0.29, diag)
    if k <= 0 or co.z < s.leg_f * 0.5:
        return c
    edge = q.nh.smoothstep(0.0, 0.05, min(diag - (band - 0.05), (band + 0.34) - diag))
    col = q.nh.lerp(STRIPE_EDGE, STRIPE, edge)
    return q.nh.lerp(c, col, k)


SPEC = q.Spec(
    name="MyrmecophagaTridactyla",
    leg_f=0.30, leg_h=0.30, length=0.95, girth=(0.17, 0.19), belly=1.0,
    leg_r=(0.052, 0.058), leg_taper=0.62, foot="knuckle", foot_r=1.1, stride=0.09,
    neck_len=0.20, neck_angle=14, neck_r=(0.10, 0.075),
    # the signature: an extremely long, narrow, tube-like snout, no visible jaw
    head_len=0.62, head_r=(0.055, 0.052), snout_r=(0.028, 0.026), head_pitch=18, jaw=0.0, cranium=0.85,
    eye_t=0.16, eye_u=0.55, eye_r=0.012,
    ears="round", ear_size=0.030,
    tail_len=0.62, tail_r=0.075, tail_tuft=0.16, tail_droop=0.55,
    coat=(0.52, 0.49, 0.44), dark=(0.30, 0.27, 0.23), pale=(0.72, 0.70, 0.62), skin=(0.30, 0.27, 0.23),
    countershade=0.2, pattern=shoulder_stripe, shag=0.014, voxel=0.013, max_tris=9500,
)

if __name__ == "__main__":
    q.main(SPEC)
