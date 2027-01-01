"""
Procedural Ailurarctos lufengensis (Late Miocene, ~8 Ma, Lufeng, Yunnan, China)
for map colonies. An early member of the giant panda line (Ailuropodini), known
from teeth, jaws and a radial sesamoid (the "false thumb"); its body is
restored on the giant panda's plan, a little smaller: a stocky, round-bodied
bear with short thick legs, a very broad, round head widened by the big chewing
muscles (bamboo crusher), a short muzzle, big round ears and a stub tail.
Coat is unknown: an inferred brown body with a paler face, darker eye patches
and dark ears (a hint of the later panda mask, not the full black-and-white).
See tools/dossiers/animals/ailurarctos_lufengensis.md.

Built with nh_neo_quad.py plus the bear head and paws of
agriotherium_africanum.py (install). Faces -Y, pivot on the ground.

--rest: the curled-up lying pose (AilurarctosLufengensisRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).
The bear head/paws (bear.head etc, via extra=/pattern=/extra_details=) are placed through
nh_neo_quad's own Layout, so they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/ailurarctos_lufengensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AilurarctosLufengensis.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
import agriotherium_africanum as bear  # noqa: E402  (bear head / paws kit)

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

# Head: the giant panda's (photos: front and side faces, Commons "Lightmatter panda", "Panda géant
# tête"): as wide as long across the cheeks (zygomatic arches + masseters), a round high crown, a
# short muzzle (eye to nose ~0.36 head length) that narrows sharply in front of the cheeks, a small
# nose pad, small eyes set well forward. Ailurarctos' jaws and teeth are already of this crushing
# type (en.wikipedia "Ailurarctos"), so the broad face is kept, a little less extreme.
PANDA_HEAD = [
    (-0.14, 0.42, -0.40, 0.48),
    (0.03, 0.56, -0.56, 0.66),
    (0.20, 0.60, -0.62, 0.74),
    (0.38, 0.57, -0.62, 0.74),
    (0.52, 0.47, -0.55, 0.60),
    (0.62, 0.34, -0.46, 0.38),
    (0.71, 0.27, -0.40, 0.28),
    (0.82, 0.24, -0.34, 0.23),
    (0.92, 0.22, -0.28, 0.20),
    (0.98, 0.19, -0.20, 0.16),
    (1.015, 0.13, -0.06, 0.09),
]

FACE = dict(
    HEAD=PANDA_HEAD, eye_t=0.53, muzzle_t=0.66, brow=0.025, cheek=0.07, cheek_t=0.34, masseter=0.03, lips=0.015,
    lip_t=(0.66, 0.76, 0.90, 0.98),
    muzzle=(0.80, 0.75, 0.66), muzzle_from=0.30, muzzle_amount=0.9,
    patch=(0.16, 0.11, 0.08), patch_t=0.66, patch_u=0.12, patch_x=0.28, patch_r=(0.14, 0.10, 0.16), face_shag=0.0,
    ear_at=(0.16, 0.50, 0.40), ear_h=0.30, ear_w=0.22, ear_splay=0.55, ear_col=(0.15, 0.11, 0.08),
    nose=0.85, nose_u=0.08, mouth_r=0.007, mouth_u=-0.17, mouth_step=0.042, eye_fwd=0.55, claw=1.25,
)


def pale_face(co, n, c, s):
    """The pale face covers the whole head in front of the ears (bear.face_paint paints the
    muzzle/eye patches); here the cheeks and throat behind the muzzle are lightened too, and the
    shoulders and legs darken (inferred, as the panda's dark girdle and limbs)."""
    L = q.Layout(s)
    t, u, x, d = bear._head_tu(co, s)
    if -0.25 < t < 0.55 and (d - L.F * (t * s.head_len)).length < s.head_len * 0.78:
        k = nh.smoothstep(-0.20, 0.05, t)
        c = nh.lerp(c, (0.74, 0.68, 0.58), 0.85 * k)
    leg = nh.smoothstep(s.leg_f * 0.95, s.leg_f * 0.55, co.z)
    c = nh.lerp(c, s.dark, 0.7 * leg)
    return c


FACE["pattern"] = pale_face

SPEC = q.Spec(
    name="AilurarctosLufengensisRest" if REST else "AilurarctosLufengensis",
    rest=REST,
    leg_f=0.30, leg_h=0.29, length=0.60, girth=(0.23, 0.24), belly=1.12, hump=0.06, hump_y=-0.32,
    leg_r=(0.082, 0.088), leg_taper=0.78, foot="plantigrade", foot_r=1.05, stride=0.10,
    neck_len=0.11, neck_angle=16, neck_r=(0.20, 0.17),
    head_len=0.27, head_r=(0.06, 0.06), snout_r=(0.025, 0.025), head_pitch=22, jaw=0.0,
    eye_t=0.53, eye_u=0.55, eye_r=0.017, ears="none",
    tail_len=0.07, tail_r=0.035, tail_droop=0.8,
    coat=(0.34, 0.25, 0.17), dark=(0.15, 0.11, 0.08), pale=(0.62, 0.55, 0.45), countershade=0.25,
    pattern=bear.face_paint, extra=bear.head, extra_details=bear.face_details,
    shag=0.012, shag_mask=bear.head_shag, voxel=0.014, max_tris=5600,
)

if __name__ == "__main__":
    bear.install(FACE)
    q.main(SPEC)
