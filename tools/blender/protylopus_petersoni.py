"""
Procedural Protylopus petersoni (middle-late Eocene of North America), the
oldest and smallest known camel, for map colonies.

Small-dog-sized forest browser (~80 cm, ~26 kg) with a camelid-shaped head
(reused from aepycamelus_giraffinus.py) but PLAIN HOOFED feet rather than the
padded two-toe feet of later camelids -- Protylopus's four-toed feet carried
true hooves (per-species trait: pads had not yet evolved). Front legs shorter
than the hind legs (nh_neo_quad's default legs already taper this way).
Built on nh_neo_quad.py defaults for torso/legs, camel head/neck reused from
aepycamelus_giraffinus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/protylopus_petersoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtylopusPetersoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
_default_torso, _default_leg_front, _default_leg_hind = q.torso, q.leg_front, q.leg_hind
import aepycamelus_giraffinus as ac  # noqa: E402 (camel head/neck only; torso/legs stay default)
# Importing aepycamelus_giraffinus runs its top-level code, which overrides q.torso/leg_front/
# leg_hind with its own hardcoded (absolute-coordinate) camel trunk and legs -- not reusable at a
# different size. Restore the generic defaults; only the parametric head/neck (built from the
# Spec's own head_len/neck_len via L.F/L.U) is genuinely reusable at any scale.
q.torso, q.leg_front, q.leg_hind = _default_torso, _default_leg_front, _default_leg_hind
q.neck_head = ac.camel_neck_head
# torso/legs stay nh_neo_quad's generic defaults (Protylopus was not yet shaped like a camel's
# deep tucked-up trunk, and its feet carried hooves rather than the camelid pads of later genera)

SPEC = q.Spec(
    name="ProtylopusPetersoni",
    leg_f=0.34, leg_h=0.40, length=0.62, girth=(0.115, 0.135),
    leg_r=(0.034, 0.038), leg_taper=0.62, foot="hoof", stride=0.09,
    neck_len=0.30, neck_angle=40, neck_r=(0.075, 0.050),
    head_len=0.24, head_r=(0.045, 0.055), snout_r=(0.028, 0.034), head_pitch=25, jaw=1.0,
    eye_t=0.33, eye_u=0.07 * 0.24 / 0.055, eye_r=0.011, ears="none",
    tail_len=0.22, tail_r=0.014, tail_tuft=0.0, tail_droop=0.8,
    coat=(0.62, 0.46, 0.30), dark=(0.42, 0.30, 0.19), pale=(0.84, 0.76, 0.62),
    hoof_col=(0.20, 0.16, 0.13), countershade=0.5, voxel=0.009, max_tris=3400,
    extra=ac.camel_extra, extra_details=ac.camel_face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
