"""
Procedural Toxodon platensis (Pleistocene of South America) for map colonies:
a toxodontid notoungulate, one of South America's native hoofed mammals,
described by Owen from the skull Darwin bought in Uruguay.

Rhino-sized (~2.7 m, ~1.1 t) and barrel-bodied on short, straight, pillar legs
with three-toed feet; the hind legs are longer than the front, but the tall
withers spines keep the back about level from shoulders to rump. Short thick
neck carrying a huge head low: the skull is about as deep as long (very deep
lower jaw), broad across the cheek arches, pinched behind a broad, squared
muzzle (triangular from above). Small round ears high on the skull, short
hanging tail. Grey-brown, sparsely haired skin (inferred).
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/toxodon_platensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ToxodonPlatensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402


def _extra(b, L):
    """Toxodont head, neck and withers (Lydekker 1894 / Museo de La Plata mounts): a very deep
    lower jaw with a broad, rounded angle under the cheeks, wide cheek arches, a broad squared
    muzzle pad, one thick neck mass, and the tall withers spines that keep the back level."""
    s = L.s
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    c = s.coat
    # mandible: deep rounded angle under the back of the skull, deep body under the cheek teeth
    b.add(nh.ellipsoid(L.h(0.28, 0, -hr[1] / HL * 1.05), (hr[0] * 0.90, HL * 0.22, hr[1] * 0.78)), c)
    b.add(nh.ellipsoid(L.h(0.58, 0, -sr[1] / HL * 1.05), (sr[0] * 0.95, HL * 0.22, sr[1] * 0.60)), c)
    # cheek arches: broad zygomatic flare just in front of the ears
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.30, sx * hr[0] / HL * 0.78, -0.01), (hr[0] * 0.38, HL * 0.16, hr[1] * 0.42)), c)
    # broad squared muzzle (wide incisor arcade): two lip pads side by side
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.93, sx * sr[0] / HL * 0.48, -0.02), (sr[0] * 0.62, sr[1] * 0.72, sr[1] * 0.95)), c)
    # thick neck: one smooth mass from the chest to the back of the skull
    mid = (L.neck0 + L.head0) * 0.5
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0.03, -0.01))), (0.24, s.neck_len * 0.9, 0.25)), c)
    # withers: long low ridge over the shoulders, fading back along the spine, so the back line
    # stays level although the front legs are the shorter pair
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + gy * 0.75, L.zf + gz * 0.55), (gy * 0.70, s.length * 0.45, gz * 0.62)), c)
    # rump: rounded croup over the hips, tail set low
    b.add(nh.ellipsoid((0, L.yh - gy * 0.25, L.zh + gz * 0.12), (gy * 0.98, gy * 1.6, gz * 0.88)), c)


SPEC = q.Spec(
    name="ToxodonPlatensis",
    # Lydekker 1894 skeleton, Museo de La Plata and Ghent mounts, Horsfall 1913 restoration:
    # height (withers) / length (snout-rump) ~0.52; belly clearance ~0.30 of height; head ~0.22 of
    # length, about as deep as long, carried low; hind legs longer than front, back about level
    leg_f=0.40, leg_h=0.50, length=1.00, girth=(0.34, 0.33), belly=1.22,
    leg_r=(0.095, 0.10), leg_taper=0.72, foot="pillar", stride=0.10,
    neck_len=0.28, neck_angle=-12, neck_r=(0.20, 0.19),
    head_len=0.56, head_r=(0.20, 0.23), snout_r=(0.17, 0.15), head_pitch=36, jaw=1.9,
    eye_t=0.36, eye_u=0.38,
    ears="round", ear_size=0.10,
    tail_len=0.36, tail_r=0.045, tail_tuft=0.025, tail_droop=0.85,
    coat=(0.43, 0.39, 0.34), dark=(0.30, 0.27, 0.23), pale=(0.58, 0.54, 0.47), countershade=0.5,
    shag=0.004, voxel=0.02, max_tris=4500,
    extra=_extra,
)

if __name__ == "__main__":
    q.main(SPEC)
