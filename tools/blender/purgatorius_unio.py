"""
Procedural Purgatorius unio (Montana, earliest Paleocene, ~65.9 Ma) for map colonies. Built with nh_pal_quad.py.

The earliest known plesiadapiform, the stem of the primates: a squirrel-sized climber about
15 cm long plus a longer tail, whose ankle bones show it could rotate its feet to climb down
tree trunks. Drawn like a small tree shrew or squirrel: a short pointed snout, eyes on the
sides of the head (not yet forward-facing), small round ears, grasping hands and feet and a
long, bushy tail. Coat: reddish brown with a pale belly (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/purgatorius_unio.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Purgatorius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="PurgatoriusRest" if REST else "Purgatorius",
    rest=REST,
    length=0.38, shoulder=0.265, hip=0.305, width=0.09, depth=0.105, arch=0.05,
    fore_r=0.028, hind_r=0.044, shin=0.6, foot="paw", foot_r=0.03, toes=5, hock=0.3, stride=0.06,
    neck_len=0.08, neck_angle=32, neck_r=0.06,
    head_len=0.19, head_w=0.40, head_h=0.40, snout=0.85, snout_r=(0.24, 0.08), snout_tilt=10, jaw=0.8, jaw_r=0.14,
    ear=0.18, ear_shape="round", eye=0.085, eye_pos=(0.36, -0.22, 0.13), nose_col=(0.22, 0.14, 0.12),
    tail_len=0.5, tail_r=0.036, tail_bush=0.6, tail_tuft=0.045, tail_angle=-30, tail_curl=50,
    coat=(0.56, 0.36, 0.22), back=(0.40, 0.25, 0.15), pale=(0.88, 0.80, 0.66), pale_amt=0.9,
    voxel=0.008, max_tris=10000, ground=(0.30, 0.38, 0.22),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): treeshrew-like face, large dark eyes set in with lids, nose leather
    eye_style="set", eye_fwd=0.25, eye_sink=0.35, lid=0.2, brow=0.35, iris=(0.07, 0.05, 0.04),
    nose_pad=0.8, nostrils=0.22, nostril_style="side", lip=0.006, lip_corner=0.0, face_res=1,
    ear_cup=0.6, ear_turn=30,
)


if __name__ == "__main__":
    q.main(SPEC)
