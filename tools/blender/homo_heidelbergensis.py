"""
Procedural Homo heidelbergensis (Middle Pleistocene, Africa and Europe): a tall, big-boned, heavily built human with a huge continuous brow ridge, a long low braincase, a big nose and no chin, with a hide wrap.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models) and the sculpted hominin head of homo_erectus.py (hominin_head) after Kabwe 1 and
Petralona: a bigger, higher braincase than erectus (~1250 cc), a massive double-arched brow
torus, a large projecting midface with a big broad nose, a heavy jaw with almost no chin, and a
full beard. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_heidelbergensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoHeidelbergensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402
import homo_erectus as he  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (HomoHeidelbergensisRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="HomoHeidelbergensis",
    stature=1.75, leg=0.47, arm=0.43, shoulder=0.155, hip=0.12, chest=0.115, belly=1.05, bulk=1.15,
    head=0.068, muzzle=0.3, brow=1.25, forehead=0.0, stoop=2, toe_splay=0.0, fur=0.0,
    hair=(0.12, 0.07, 0.04), skin=(0.52, 0.36, 0.26), wrap=(0.42, 0.30, 0.18), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.04, nose=1.2,
    chin=0.0, midface=0.7, vault=0.55, bun=0.5, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.04, pitch=5, vault=1.16, length=1.06, breadth=1.06, brow=1.6, prog=0.8, nose=1.3, nose_w=1.15,
            chin=0.15, cheek=1.1, jaw=1.15, keel=0.0, occ=0.8, lips=0.95, hair=(0.08, 0.055, 0.04),
            skin=(0.50, 0.35, 0.26), lip=(0.40, 0.25, 0.21), beard=0.85, hairline=0.95, hair_len=0.009)

if __name__ == "__main__":
    he.install(SPEC, HEAD)
    q.main(SPEC)
