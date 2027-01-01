"""
Procedural Paranthropus boisei (Early Pleistocene, ~2.3-1.34 Ma, East Africa; 'Nutcracker Man',
OH 5 and KNM-ER 406): a robust australopith, males ~1.37 m and ~49 kg, females ~1.24 m and
~34 kg; small braincase (~500 cc) with a sagittal crest for the huge temporalis muscles, the
widest, flattest face of any hominin with cheekbones flaring forward and out (a "dished" face),
a flat nose sunk between them, a massive deep jaw and no chin; long arms, short legs.

The body is nh_neo_hominin.py's anatomical body (human_body) with australopith proportions and
no hide wrap; the head and the hair coat come from homo_erectus.py (hominin_head, install with
`fur`). Coat colour is inferred (dark brown, like the Kennis restorations). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/paranthropus_boisei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ParanthropusBoisei.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import homo_erectus as he  # noqa: E402
import nh_neo_hominin as q  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (ParanthropusBoiseiRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="ParanthropusBoisei",
    stature=1.35, leg=0.44, arm=0.49, shoulder=0.142, hip=0.13, chest=0.118, belly=1.18, bulk=1.15, waist=1.08,
    head=0.072, muzzle=0.5, brow=0.8, forehead=0.0, stoop=7, toe_splay=0.15, fur=0.0,
    hair=(0.16, 0.11, 0.07), skin=(0.36, 0.27, 0.22), wrap=None, shag=0.0, stride=0.13,
    forearm=0.92, shin=0.86, glutes=0.8, pecs=0.6,
    sclera=(0.30, 0.22, 0.16), eye=0.15, chin=0.0, vault=0.3, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.18, pitch=4, vault=0.74, length=0.86, breadth=1.0, brow=0.9, prog=1.2, nose=0.2, nose_w=1.4,
            chin=0.0, cheek=2.0, jaw=1.45, keel=0.0, crest=1.0, occ=0.6, lips=0.95, ear=1.05,
            hair=(0.16, 0.11, 0.07), skin=(0.36, 0.27, 0.22), lip=(0.27, 0.19, 0.16), sclera=(0.44, 0.33, 0.25),
            iris=(0.30, 0.17, 0.07), beard=0.55, hairline=1.6, hair_len=0.008,
            fur=(0.16, 0.11, 0.07), fur_len=0.007)

if __name__ == "__main__":
    he.install(SPEC, HEAD)
    q.main(SPEC)
