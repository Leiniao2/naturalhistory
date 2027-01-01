"""
Procedural Orrorin tugenensis (Late Miocene, ~6.1-5.7 Ma, Lukeino Formation, Tugen Hills, Kenya):
a chimpanzee-sized early hominin (~30-50 kg) known from femora (BAR 1002'00) showing habitual
bipedalism, a curved finger phalanx and a humerus suited to climbing, and small, thick-enamelled
teeth. No skull is known: the head is inferred from the closest relatives (chimpanzee and
Ardipithecus) - a small low braincase, a brow bar, a strongly projecting muzzle with a flat
nose, large ears.

The body is nh_neo_hominin.py's anatomical body (human_body) with ape-like proportions (long
arms, short legs) walking upright, no hide wrap; the head and hair coat come from
homo_erectus.py (hominin_head, install with `fur`). Coat colour inferred (black-brown, as
chimpanzees). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/orrorin_tugenensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OrrorinTugenensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import homo_erectus as he  # noqa: E402
import nh_neo_hominin as q  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (OrrorinTugenensisRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="OrrorinTugenensis",
    stature=1.1, leg=0.42, arm=0.52, shoulder=0.14, hip=0.12, chest=0.112, belly=1.15, bulk=1.05, waist=1.05,
    head=0.074, muzzle=0.8, brow=0.8, forehead=0.0, stoop=10, toe_splay=0.5, fur=0.0,
    hair=(0.09, 0.065, 0.05), skin=(0.38, 0.30, 0.25), wrap=None, shag=0.0, stride=0.12,
    forearm=1.0, shin=0.84, glutes=0.7, pecs=0.6,
    sclera=(0.36, 0.27, 0.20), eye=0.15, chin=0.0, vault=0.3, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.18, pitch=2, vault=0.70, length=0.84, breadth=0.90, brow=1.0, prog=2.0, nose=0.0, nose_w=1.2,
            chin=0.0, cheek=1.0, jaw=1.2, keel=0.0, crest=0.0, occ=0.6, lips=1.15, ear=1.35,
            hair=(0.09, 0.065, 0.05), skin=(0.38, 0.30, 0.25), lip=(0.30, 0.23, 0.20), sclera=(0.36, 0.27, 0.20),
            iris=(0.30, 0.17, 0.07), beard=0.6, hairline=1.6, hair_len=0.009,
            fur=(0.09, 0.065, 0.05), fur_len=0.008)

if __name__ == "__main__":
    he.install(SPEC, HEAD)
    q.main(SPEC)
