"""
Procedural Ursavus elmensis (= Ballusia elmensis; Early-Middle Miocene, ~23-16 Ma,
Europe) for map colonies. The 'dawn bear', the earliest undisputed true bear:
small (between a large cat and a wolf), long-bodied and fairly short-legged,
plantigrade, with a longer tail than modern bears and a bear face with a
longer, narrower muzzle (the primitive ursid skull is less shortened; restored
on small bears such as the sun and black bears, with a longer snout). Coat
colour is unknown: a plain brown with a paler muzzle is used.
See tools/dossiers/animals/ursavus_elmensis.md.

Built with nh_neo_quad.py plus the bear head and paws of
agriotherium_africanum.py (install). Faces -Y, pivot on the ground.

--rest: the lying-down pose (UrsavusElmensisRest.fbx, species.json restModel) - nh_neo_quad.py's
generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism); the bear head/paws
(bear.head etc, via extra=/pattern=/extra_details=) are placed through nh_neo_quad's own Layout, so
they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/ursavus_elmensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/UrsavusElmensis.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import agriotherium_africanum as bear  # noqa: E402  (bear head / paws kit)

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

# Head: a primitive ursid / small bear profile - cranium narrower than the short-faced bears, a
# shallow stop and a long, tapering but blunt-ended muzzle (eye to nose ~0.5 head length, as in
# Ursavus and early ursine skulls), nose pad at the tip, ears round but a little larger and higher.
URSAVUS_HEAD = [
    (-0.12, 0.36, -0.34, 0.40),
    (0.04, 0.47, -0.47, 0.50),
    (0.20, 0.50, -0.50, 0.54),
    (0.36, 0.47, -0.48, 0.53),
    (0.48, 0.40, -0.43, 0.44),
    (0.57, 0.31, -0.38, 0.31),
    (0.68, 0.25, -0.33, 0.23),
    (0.82, 0.215, -0.29, 0.19),
    (0.96, 0.195, -0.255, 0.17),
    (1.07, 0.18, -0.21, 0.15),
    (1.13, 0.15, -0.13, 0.12),
    (1.16, 0.10, -0.03, 0.07),
]

FACE = dict(
    HEAD=URSAVUS_HEAD, eye_t=0.48, muzzle_t=0.58, brow=0.03, cheek=0.035, cheek_t=0.32, masseter=0.018, lips=0.012,
    lip_t=(0.60, 0.72, 0.98, 1.08),
    muzzle=(0.52, 0.42, 0.31), muzzle_from=0.54,
    ear_at=(0.18, 0.43, 0.38), ear_h=0.30, ear_w=0.19, ear_point=0.25,
    nose=0.85, nose_u=0.09, mouth_r=0.009, mouth_u=-0.16, mouth_step=0.06, eye_fwd=0.45, face_shag=0.3, claw=1.3,
)

SPEC = q.Spec(
    name="UrsavusElmensisRest" if REST else "UrsavusElmensis",
    rest=REST,
    leg_f=0.25, leg_h=0.25, length=0.58, girth=(0.15, 0.155), belly=1.07, hump=0.05, hump_y=-0.30,
    leg_r=(0.050, 0.055), leg_taper=0.74, foot="plantigrade", foot_r=1.0, stride=0.09,
    neck_len=0.12, neck_angle=16, neck_r=(0.12, 0.10),
    head_len=0.22, head_r=(0.05, 0.05), snout_r=(0.022, 0.022), head_pitch=16, jaw=0.0,
    eye_t=0.48, eye_u=0.60, eye_r=0.013, ears="none",
    tail_len=0.22, tail_r=0.032, tail_droop=0.75,
    coat=(0.33, 0.25, 0.18), dark=(0.20, 0.15, 0.10), pale=(0.52, 0.42, 0.31), countershade=0.3,
    pattern=bear.face_paint, extra=bear.head, extra_details=bear.face_details,
    shag=0.007, shag_mask=bear.head_shag, voxel=0.011, max_tris=3300,
)

if __name__ == "__main__":
    bear.install(FACE)
    q.main(SPEC)
