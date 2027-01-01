"""
Procedural Homo habilis (Early Pleistocene, East and South Africa): a small, light, long-armed early human about 1.2 m tall, with a small rounded skull, a modest brow, a forward-jutting face with no chin, and no clothing.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models) and the sculpted hominin head of homo_erectus.py (hominin_head) after KNM-ER 1813 /
OH 24 and the Kennis restoration: a rounded braincase (~550-650 cc), a thin arched brow, a flat
broad nose with no projecting bridge, a strongly prognathic mouth with full lips, no chin.
The arms are long (brachial proportions of OH 62). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_habilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoHabilis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402
import homo_erectus as he  # noqa: E402

REST = "--rest" in sys.argv   # seated, knapping a stone (HomoHabilisRest.fbx); the generic
                              # sit_knap pose of nh_neo_hominin.py, via homo_erectus.py's install()

SPEC = q.Spec(
    name="HomoHabilis",
    stature=1.25, leg=0.43, arm=0.47, shoulder=0.14, hip=0.11, chest=0.10, belly=1.15, bulk=0.9,
    head=0.060, muzzle=0.4, brow=0.7, forehead=0.0, stoop=5, toe_splay=0.0, fur=0.0,
    hair=(0.16, 0.10, 0.06), skin=(0.46, 0.31, 0.22), wrap=(0.38, 0.28, 0.17), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=0.7, forearm=0.88, shin=0.88,
    chin=0.0, midface=0.5, vault=0.3, bun=0.0, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD = dict(scale=1.12, pitch=6, vault=0.92, length=0.90, breadth=0.93, brow=0.55, prog=1.3, nose=0.45, nose_w=1.35,
            chin=0.0, cheek=1.0, jaw=1.05, keel=0.0, occ=0.5, lips=1.25, ear=1.05, hair=(0.09, 0.06, 0.04),
            skin=(0.44, 0.30, 0.22), lip=(0.34, 0.22, 0.18), beard=0.25, hairline=0.85, hair_len=0.008)

if __name__ == "__main__":
    he.install(SPEC, HEAD)
    q.main(SPEC)
