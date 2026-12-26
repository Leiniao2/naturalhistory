"""
Procedural Camelops hesternus (Pleistocene of North America), the last native
camel of North America, for map colonies.

Dromedary-sized but taller at the shoulder (~2.2 m) with longer legs and a
steeply sloping hindquarters; broad camelid foot pads (nh_neo_quad's "pillar"
foot). Camelid head reused from aepycamelus_giraffinus.py (parametric);
torso/legs stay nh_neo_quad's generic defaults, bulkier than its smaller
relatives. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/camelops_hesternus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CamelopsHesternus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
_default_torso, _default_leg_front, _default_leg_hind = q.torso, q.leg_front, q.leg_hind
import aepycamelus_giraffinus as ac  # noqa: E402 (camel head/neck only)
q.torso, q.leg_front, q.leg_hind = _default_torso, _default_leg_front, _default_leg_hind
q.neck_head = ac.camel_neck_head

HEAD_LEN, HEAD_R1 = 0.40, 0.088

SPEC = q.Spec(
    name="CamelopsHesternus",
    leg_f=0.98, leg_h=0.90, length=1.10, girth=(0.225, 0.27),
    leg_r=(0.085, 0.09), leg_taper=0.55, foot="pillar", foot_r=0.85, stride=0.13,
    neck_len=0.66, neck_angle=46, neck_r=(0.165, 0.10),
    head_len=HEAD_LEN, head_r=(0.08, HEAD_R1), snout_r=(0.052, 0.068), head_pitch=22, jaw=1.15,
    eye_t=0.33, eye_u=0.07 * HEAD_LEN / HEAD_R1, eye_r=0.021, ears="none",
    tail_len=0.30, tail_r=0.025, tail_tuft=0.02, tail_droop=0.85,
    # no hump: humps are a later adaptation unique to Camelus, not shared by Camelops
    coat=(0.70, 0.54, 0.36), dark=(0.48, 0.33, 0.20), pale=(0.88, 0.82, 0.69),
    leg_col=(0.82, 0.76, 0.64), countershade=0.5, voxel=0.017, max_tris=7200,
    extra=ac.camel_extra, extra_details=ac.camel_face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
