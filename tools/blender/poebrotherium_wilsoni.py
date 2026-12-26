"""
Procedural Poebrotherium wilsoni (Oligocene of North America), the 'gazelle
camel' of the White River badlands, for map colonies.

Slender, sheep-sized camelid (~90 cm), longer necked and longer legged than
Protylopus but still hoofed rather than padded (per-species trait: the broad
camelid foot pad had not yet evolved). Camelid-shaped head reused from
aepycamelus_giraffinus.py (fully parametric via Spec.head_len/neck_len, so it
scales correctly); torso and legs stay nh_neo_quad's generic defaults with a
fast, gazelle-like build. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/poebrotherium_wilsoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PoebrotheriumWilsoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
_default_torso, _default_leg_front, _default_leg_hind = q.torso, q.leg_front, q.leg_hind
import aepycamelus_giraffinus as ac  # noqa: E402 (camel head/neck only)
q.torso, q.leg_front, q.leg_hind = _default_torso, _default_leg_front, _default_leg_hind
q.neck_head = ac.camel_neck_head

HEAD_LEN, HEAD_R1 = 0.27, 0.058

SPEC = q.Spec(
    name="PoebrotheriumWilsoni",
    leg_f=0.45, leg_h=0.50, length=0.68, girth=(0.125, 0.145),
    leg_r=(0.034, 0.038), leg_taper=0.55, foot="hoof", stride=0.14,
    neck_len=0.38, neck_angle=42, neck_r=(0.08, 0.052),
    head_len=HEAD_LEN, head_r=(0.05, HEAD_R1), snout_r=(0.030, 0.036), head_pitch=22, jaw=1.0,
    eye_t=0.33, eye_u=0.07 * HEAD_LEN / HEAD_R1, eye_r=0.012, ears="none",
    tail_len=0.20, tail_r=0.013, tail_tuft=0.0, tail_droop=0.8,
    coat=(0.68, 0.52, 0.34), dark=(0.46, 0.33, 0.21), pale=(0.86, 0.79, 0.65),
    hoof_col=(0.20, 0.16, 0.13), countershade=0.5, voxel=0.009, max_tris=3800,
    extra=ac.camel_extra, extra_details=ac.camel_face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
