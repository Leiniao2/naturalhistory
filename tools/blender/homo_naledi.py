"""
Procedural Homo naledi (Middle Pleistocene, South Africa): a small, slender human about 1.45 m tall with a small, rounded braincase, a human-like body and legs, long arms and curved climbing fingers, and no chin.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models) and the sculpted hominin head of homo_erectus.py (hominin_head) after DH1/LES1 and the
Gurche restoration: a small (~465-610 cc), low, erectus-like braincase on a small face, a
moderate arched brow, a flattish broad nose, mild prognathism and no chin. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/homo_naledi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoNaledi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402
import homo_erectus as he  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (HomoNalediRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="HomoNaledi",
    stature=1.44, leg=0.45, arm=0.46, shoulder=0.14, hip=0.11, chest=0.10, belly=1.0, bulk=0.92,
    head=0.056, muzzle=0.3, brow=0.6, forehead=0.0, stoop=3, toe_splay=0.0, fur=0.0,
    hair=(0.15, 0.09, 0.055), skin=(0.44, 0.30, 0.21), wrap=(0.38, 0.28, 0.17), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=0.8, forearm=0.84, shin=0.94,
    chin=0.0, midface=0.4, vault=0.3, bun=0.0, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.02, pitch=5, vault=0.86, length=0.90, breadth=0.92, brow=0.75, prog=1.2, nose=0.7, nose_w=1.2,
            chin=0.0, cheek=0.85, jaw=0.85, keel=0.0, occ=0.6, lips=1.1, ear=1.15, hair=(0.08, 0.055, 0.04),
            skin=(0.42, 0.29, 0.21), lip=(0.33, 0.21, 0.17), beard=0.6, hairline=1.0, hair_len=0.010)

if __name__ == "__main__":
    he.install(SPEC, HEAD)
    q.main(SPEC)
