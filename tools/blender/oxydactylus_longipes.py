"""
Procedural Oxydactylus longipes (late Oligocene - middle Miocene of North
America), a giraffe-necked camel, for map colonies.

Very long legs and neck (~2 m at the shoulder), held upright to browse
treetop leaves, but -- per-species trait -- still walking on spread, hoofed
toes rather than the fused two-toe pad of later camelids (that pad is given
to Hemiauchenia and Camelops below, not here). Camelid head reused from
aepycamelus_giraffinus.py (fully parametric); torso/legs stay nh_neo_quad's
generic defaults, tall and slender. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/oxydactylus_longipes.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OxydactylusLongipes.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
_default_torso, _default_leg_front, _default_leg_hind = q.torso, q.leg_front, q.leg_hind
import aepycamelus_giraffinus as ac  # noqa: E402 (camel head/neck only)
q.torso, q.leg_front, q.leg_hind = _default_torso, _default_leg_front, _default_leg_hind
q.neck_head = ac.camel_neck_head

HEAD_LEN, HEAD_R1 = 0.40, 0.085

SPEC = q.Spec(
    name="OxydactylusLongipes",
    leg_f=1.05, leg_h=1.00, length=0.92, girth=(0.165, 0.21),
    leg_r=(0.06, 0.065), leg_taper=0.5, foot="hoof", stride=0.14,
    neck_len=1.0, neck_angle=58, neck_r=(0.145, 0.085),
    head_len=HEAD_LEN, head_r=(0.07, HEAD_R1), snout_r=(0.045, 0.06), head_pitch=20, jaw=1.1,
    eye_t=0.33, eye_u=0.07 * HEAD_LEN / HEAD_R1, eye_r=0.019, ears="none",
    tail_len=0.34, tail_r=0.022, tail_tuft=0.02, tail_droop=0.85,
    coat=(0.72, 0.56, 0.35), dark=(0.52, 0.34, 0.20), pale=(0.88, 0.82, 0.68),
    hoof_col=(0.20, 0.16, 0.13), countershade=0.6, voxel=0.015, max_tris=6400,
    extra=ac.camel_extra, extra_details=ac.camel_face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
