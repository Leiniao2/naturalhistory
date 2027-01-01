"""
Procedural Poebrotherium wilsoni (latest Eocene - early Oligocene, ~37-30 Ma,
White River beds of the western United States), the 'sheep camel', for map
colonies.

A slender, sheep-sized early camelid (~90 cm tall): long, thin legs on two
narrow hoofed toes (no pads yet; digits 1, 4 and 5 lost, metapodials long and
unfused), a moderately long neck carried up at ~45 degrees, a small llama-like
head, a level back, deep chest and tucked flank - built for running like a
gazelle or small deer. Coat inferred: warm brown above, pale belly and inner
legs, paler face and lips. See tools/dossiers/animals/poebrotherium_wilsoni.md.

Built with nh_neo_quad.py plus the camelid kit in
hemiauchenia_macrocephala.py (install). Faces -Y, pivot on the ground.

--rest: the lying-down pose (PoebrotheriumWilsoniRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py and
hemiauchenia_macrocephala.py for the mechanism).

Usage:
  blender --background --python tools/blender/poebrotherium_wilsoni.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/PoebrotheriumWilsoni.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import hemiauchenia_macrocephala as cam  # noqa: E402  (camelid kit)
import aepycamelus_giraffinus as ac  # noqa: E402  (head profile constants)

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

HEAD_LEN = 0.21
FACE = dict(feet="hoof", width=1.0, rump_rise=0.06, neck_bow=0.06, ear=0.38,
            belly=(0.88, 0.82, 0.70), belly_line=0.18, throat=0.5,
            legs=(0.80, 0.70, 0.55), legs_amount=0.35, face=(0.52, 0.42, 0.32))

SPEC = q.Spec(
    name="PoebrotheriumWilsoniRest" if REST else "PoebrotheriumWilsoni",
    rest=REST,
    leg_f=0.40, leg_h=0.42, length=0.44, girth=(0.085, 0.13),
    leg_r=(0.030, 0.032), leg_taper=0.55, foot="hoof", stride=0.09,
    neck_len=0.36, neck_angle=46, neck_r=(0.065, 0.045),
    head_len=HEAD_LEN, head_r=(0.038, 0.045), snout_r=(0.024, 0.03), head_pitch=24, jaw=0.0,
    eye_t=ac.EYE_T, eye_u=ac.EYE_U / (0.045 / HEAD_LEN), eye_r=0.0115, ears="none",
    tail_len=0.17, tail_r=0.012, tail_tuft=0.0, tail_droop=0.8,
    coat=(0.62, 0.45, 0.29), dark=(0.45, 0.31, 0.19), pale=(0.88, 0.82, 0.70),
    hoof_col=(0.18, 0.14, 0.11), countershade=0.6,
    pattern=cam.coat, extra_details=cam.face_details, voxel=0.0075, max_tris=3300,
)

if __name__ == "__main__":
    cam.install(FACE)
    q.main(SPEC)
