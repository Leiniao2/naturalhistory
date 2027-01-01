"""
Procedural Paranthropus robustus (Early Pleistocene, ~2.3-0.87 Ma; Swartkrans, Kromdraai,
Drimolen, South Africa): a robust australopith, males ~1.2 m and ~40 kg, females ~1.0 m and
~32 kg; a small braincase (~450-530 cc) with a low sagittal crest in males (DNH 7, SK 48), a
broad face with flaring cheekbones (less extreme than P. boisei), a flat nose, a heavy jaw and no
chin; long arms, short legs.

The body is nh_neo_hominin.py's anatomical body (human_body) with australopith proportions and
no hide wrap; the head and hair coat come from homo_erectus.py (hominin_head, install with
`fur`). Coat colour is inferred (brown). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/paranthropus_robustus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ParanthropusRobustus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import homo_erectus as he  # noqa: E402
import nh_neo_hominin as q  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (ParanthropusRobustusRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="ParanthropusRobustus",
    stature=1.2, leg=0.44, arm=0.49, shoulder=0.14, hip=0.128, chest=0.115, belly=1.15, bulk=1.1, waist=1.06,
    head=0.072, muzzle=0.5, brow=0.8, forehead=0.0, stoop=7, toe_splay=0.15, fur=0.0,
    hair=(0.20, 0.13, 0.08), skin=(0.38, 0.28, 0.22), wrap=None, shag=0.0, stride=0.13,
    forearm=0.92, shin=0.86, glutes=0.8, pecs=0.6,
    sclera=(0.44, 0.33, 0.25), eye=0.15, chin=0.0, vault=0.3, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.16, pitch=4, vault=0.74, length=0.84, breadth=0.96, brow=0.85, prog=1.15, nose=0.2, nose_w=1.3,
            chin=0.0, cheek=1.6, jaw=1.25, keel=0.0, crest=0.6, occ=0.6, lips=0.95, ear=1.05,
            hair=(0.20, 0.13, 0.08), skin=(0.38, 0.28, 0.22), lip=(0.28, 0.20, 0.17), sclera=(0.44, 0.33, 0.25),
            iris=(0.30, 0.17, 0.07), beard=0.55, hairline=1.6, hair_len=0.008,
            fur=(0.20, 0.13, 0.08), fur_len=0.007)

if __name__ == "__main__":
    he.install(SPEC, HEAD)
    q.main(SPEC)
