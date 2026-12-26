"""
Procedural Prolibytherium magnieri (middle Miocene of North Africa and
Pakistan), an early giraffid with the most extreme ossicones known in a
ruminant, for map colonies.

A moderate-sized browser on nh_neo_quad.py's generic quadruped, with a pair
of huge, flat, leaf-shaped ossicones (the male form) built with
nh_neo_quad.py's own palmate_ossicones() helper (written for Sivatherium's
palmate ossicones, reused here widened and flattened into the
"butterfly-wing" shape described for this species). Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/prolibytherium_magnieri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProlibytheriumMagnieri.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402


def wing_ossicones(mb, L, surf):
    q.palmate_ossicones(mb, L, surf, t=0.14, side=0.11, u=0.30, length=0.30, r=0.034,
                        dirn=(0.80, 0.25, 0.55), base=(0.30, 0.24, 0.17), tip=(0.78, 0.70, 0.55))


SPEC = q.Spec(
    name="ProlibytheriumMagnieri",
    leg_f=0.62, leg_h=0.65, length=0.68, girth=(0.145, 0.165),
    leg_r=(0.042, 0.046), leg_taper=0.55, foot="hoof", stride=0.12,
    neck_len=0.42, neck_angle=36, neck_r=(0.095, 0.068),
    head_len=0.27, head_r=(0.057, 0.058), snout_r=(0.034, 0.037), head_pitch=30, jaw=1.0,
    eye_t=0.35, eye_u=0.28, eye_r=0.0145, ears="point", ear_size=0.08,
    tail_len=0.26, tail_r=0.016, tail_tuft=0.02, tail_droop=0.75,
    coat=(0.62, 0.48, 0.31), dark=(0.42, 0.30, 0.19), pale=(0.85, 0.78, 0.64),
    hoof_col=(0.19, 0.16, 0.13), countershade=0.55, voxel=0.0095, max_tris=4600,
    extra_details=wing_ossicones,
)

if __name__ == "__main__":
    q.main(SPEC)
