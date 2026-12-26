"""
Procedural Hemiauchenia macrocephala (Pliocene-Pleistocene of North and South
America), the "large-headed llama", for map colonies.

Long-legged, llama-like camelid, already walking on broad camelid foot pads
(approximated here with nh_neo_quad's "pillar" foot: a broad flat pad rather
than a pointed hoof). Camelid head reused from aepycamelus_giraffinus.py
(parametric); torso/legs otherwise stay nh_neo_quad's generic defaults.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hemiauchenia_macrocephala.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HemiaucheniaMacrocephala.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
_default_torso, _default_leg_front, _default_leg_hind = q.torso, q.leg_front, q.leg_hind
import aepycamelus_giraffinus as ac  # noqa: E402 (camel head/neck only)
q.torso, q.leg_front, q.leg_hind = _default_torso, _default_leg_front, _default_leg_hind
q.neck_head = ac.camel_neck_head

HEAD_LEN, HEAD_R1 = 0.34, 0.072

SPEC = q.Spec(
    name="HemiaucheniaMacrocephala",
    leg_f=0.82, leg_h=0.80, length=0.95, girth=(0.17, 0.205),
    leg_r=(0.062, 0.067), leg_taper=0.6, foot="pillar", foot_r=0.75, stride=0.13,
    neck_len=0.62, neck_angle=48, neck_r=(0.135, 0.078),
    head_len=HEAD_LEN, head_r=(0.065, HEAD_R1), snout_r=(0.042, 0.055), head_pitch=20, jaw=1.1,
    eye_t=0.33, eye_u=0.07 * HEAD_LEN / HEAD_R1, eye_r=0.017, ears="none",
    tail_len=0.26, tail_r=0.02, tail_tuft=0.015, tail_droop=0.85,
    coat=(0.66, 0.50, 0.33), dark=(0.45, 0.31, 0.19), pale=(0.87, 0.81, 0.68),
    leg_col=(0.80, 0.74, 0.62), countershade=0.55, voxel=0.013, max_tris=5600,
    extra=ac.camel_extra, extra_details=ac.camel_face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
