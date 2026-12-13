"""
Procedural Nesodon imbricatus (Early Miocene of Patagonia) for map colonies:
a toxodontid notoungulate, a South American hoofed mammal with no living kin.

A tapir- to cow-sized grazer with a barrel body, short stout legs on three-toed
feet, a big, broad head with a blunt muzzle and chisel-like front teeth, small
ears and a short tail. Grey-brown hide.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/nesodon_imbricatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NesodonImbricatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

def _extra(b, L):
    """Toxodont head and withers: a very deep lower jaw with a broad angle under the cheeks
    (Scott 1912 skull is about as deep as long), a broad, square-fronted muzzle pad, and the
    tall dorsal spines of the withers so the back is highest over the shoulders."""
    s = L.s
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    c = s.coat
    # mandible angle and jowls: deep, wide, behind the cheek teeth
    b.add(nh.ellipsoid(L.h(0.36, 0, -hr[1] / HL * 0.85), (hr[0] * 0.95, HL * 0.22, hr[1] * 0.62)), c)
    b.add(nh.ellipsoid(L.h(0.62, 0, -sr[1] / HL * 1.0), (sr[0] * 1.0, HL * 0.2, sr[1] * 0.55)), c)
    # broad muzzle: two lip pads side by side give the blunt, squared front
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.93, sx * sr[0] / HL * 0.45, -0.02), (sr[0] * 0.62, sr[1] * 0.75, sr[1] * 0.95)), c)
    # thick neck: one smooth mass from the chest to the back of the skull (the builder's neck
    # tube is kept thin so its flat end stays buried in the chest instead of ridging the withers)
    mid = (L.neck0 + L.head0) * 0.5
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0.02, -0.02))), (0.21, s.neck_len * 0.85, 0.22)), c)
    # withers: a long low ridge over the shoulders, fading back along the spine
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + gy * 0.6, L.zf + gz * 0.60), (gy * 0.66, s.length * 0.42, gz * 0.58)), c)


SPEC = q.Spec(
    name="NesodonImbricatus",
    # Scott 1912 skeleton / Knight 1905: back highest at the withers, sloping to the rump;
    # belly clearance ~0.31 of height; short thick neck carrying a huge, deep head low
    leg_f=0.40, leg_h=0.37, length=0.90, girth=(0.29, 0.31), belly=1.08,
    leg_r=(0.085, 0.09), leg_taper=0.72, foot="pillar", stride=0.10,
    neck_len=0.25, neck_angle=-22, neck_r=(0.18, 0.18),
    head_len=0.40, head_r=(0.16, 0.18), snout_r=(0.15, 0.14), head_pitch=50, jaw=1.5,
    eye_t=0.34, eye_u=0.35,
    ears="round", ear_size=0.09,
    tail_len=0.34, tail_r=0.035, tail_tuft=0.025, tail_droop=0.9,
    coat=(0.42, 0.38, 0.33), dark=(0.30, 0.27, 0.23), pale=(0.58, 0.54, 0.47), countershade=0.5,
    shag=0.004, voxel=0.019, max_tris=4000,
    extra=_extra,
)

if __name__ == "__main__":
    q.main(SPEC)
