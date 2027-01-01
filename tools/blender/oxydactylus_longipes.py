"""
Procedural Oxydactylus longipes (late Oligocene - middle Miocene of North
America), a long-legged, long-necked early camel, for map colonies.

Very long, slim legs and a long neck held up to browse high, a level, humpless
back on a deep, narrow chest with a tucked flank, a llama-like head - but,
unlike living camelids, walking on two narrow, splayed, hoofed toes rather
than broad pads ("Unlike modern camelids, they had hooves, rather than tough
sole-pads, and splayed toes", en.wikipedia "Oxydactylus"). Coat inferred
from living camelids: tawny, rufous back, pale belly and inner legs, grey-brown
face. See tools/dossiers/animals/oxydactylus_longipes.md.

Built with nh_neo_quad.py plus the camelid kit in
hemiauchenia_macrocephala.py (install: lofted trunk, camelid legs, hooves,
neck and the aepycamelus camelid head). Faces -Y, pivot on the ground.

--rest: the lying-down pose (OxydactylusLongipesRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py and
hemiauchenia_macrocephala.py for the mechanism).

Usage:
  blender --background --python tools/blender/oxydactylus_longipes.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/OxydactylusLongipes.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import hemiauchenia_macrocephala as cam  # noqa: E402  (camelid kit)
import aepycamelus_giraffinus as ac  # noqa: E402  (head profile constants)

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

HEAD_LEN = 0.40
FACE = dict(feet="hoof", width=1.0, rump_rise=0.02, neck_bow=0.04, ear=0.36,
            belly=(0.90, 0.84, 0.72), belly_line=0.22, throat=0.5,
            legs=(0.86, 0.78, 0.64), legs_amount=0.45, face=(0.50, 0.40, 0.31))

SPEC = q.Spec(
    name="OxydactylusLongipesRest" if REST else "OxydactylusLongipes",
    rest=REST,
    leg_f=0.98, leg_h=1.0, length=0.92, girth=(0.17, 0.26),
    leg_r=(0.062, 0.066), leg_taper=0.5, foot="hoof", stride=0.17,
    neck_len=1.0, neck_angle=64, neck_r=(0.135, 0.09),
    head_len=HEAD_LEN, head_r=(0.07, 0.085), snout_r=(0.045, 0.06), head_pitch=16, jaw=0.0,
    eye_t=ac.EYE_T, eye_u=ac.EYE_U / (0.085 / HEAD_LEN), eye_r=0.019, ears="none",
    tail_len=0.32, tail_r=0.022, tail_tuft=0.018, tail_droop=0.88,
    coat=(0.70, 0.50, 0.30), dark=(0.56, 0.34, 0.18), pale=(0.90, 0.84, 0.72),
    hoof_col=(0.18, 0.14, 0.11), countershade=0.65,
    pattern=cam.coat, extra_details=cam.face_details, voxel=0.015, max_tris=5800,
)

if __name__ == "__main__":
    cam.install(FACE)
    q.main(SPEC)
