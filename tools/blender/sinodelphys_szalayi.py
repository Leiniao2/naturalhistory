"""
Procedural Sinodelphys szalayi (Liaoning, Early Cretaceous, ~125 Ma) for map colonies. Built with nh_pal_quad.py.

One of the earliest metatherians, the line of the marsupials: a mouse-sized tree-climber,
about 15 cm long with its tail, known from a skeleton with traces of fur. Drawn like a small
opossum: a long pointed snout with a pink nose, rounded dark ears, grasping feet and a long,
thin, scantily furred tail curled at the tip. Coat: grey with darker back and a pale face and
belly (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sinodelphys_szalayi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sinodelphys.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="SinodelphysRest" if REST else "Sinodelphys",
    rest=REST,
    length=0.42, shoulder=0.25, hip=0.28, width=0.10, depth=0.105, arch=0.04,
    fore_r=0.03, hind_r=0.042, shin=0.6, foot="paw", foot_r=0.03, toes=5, hock=0.3, stride=0.06,
    neck_len=0.08, neck_angle=25, neck_r=0.065,
    head_len=0.19, head_w=0.38, head_h=0.36, snout=0.95, snout_r=(0.24, 0.07), snout_tilt=14, jaw=0.85, jaw_r=0.12,
    ear=0.36, ear_shape="round", eye=0.145, eye_pos=(0.3, -0.3, 0.13), nose_col=(0.82, 0.55, 0.55),
    tail_len=0.85, tail_r=0.028, tail_angle=16, tail_curl=-42,
    coat=(0.52, 0.50, 0.47), back=(0.32, 0.30, 0.28), pale=(0.88, 0.85, 0.78), pale_amt=0.9,
    muzzle_col=(0.86, 0.82, 0.76), dark_legs=0.5, mask=(0.2, 0.18, 0.17),
    voxel=0.0085, max_tris=6800, ground=(0.30, 0.36, 0.22),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields): opossum-like metatherian face (Sinodelphys / Eomaia
    # restorations; Virginia opossum as the face analogue): large dark set eyes, a long pointed snout with a
    # pink rhinarium, thin cupped round ears
    eye_style="set", eye_fwd=0.3, eye_sink=0.3, lid=0.12, iris=(0.07, 0.05, 0.04), brow=0.35,
    nose_pad=0.8, nostrils=0.22, nostril_style="side", lip=0.004, lip_corner=0.0, lip_col=(0.37, 0.36, 0.34), face_res=1,
    ear_cup=0.6, ear_w=0.5, ear_turn=30, ear_inner=(0.78, 0.6, 0.58),
)


if __name__ == "__main__":
    q.main(SPEC)
