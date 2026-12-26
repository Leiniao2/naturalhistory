"""
Procedural Homo habilis (Early Pleistocene, East and South Africa): a small, light, long-armed early human about 1.2 m tall, with a small rounded skull, a modest brow, a forward-jutting face with no chin, and no clothing.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_habilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoHabilis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402

SPEC = q.Spec(
    name="HomoHabilis",
    stature=1.25, leg=0.43, arm=0.47, shoulder=0.14, hip=0.11, chest=0.10, belly=1.15, bulk=0.9,
    head=0.060, muzzle=0.4, brow=0.7, forehead=0.0, stoop=5, toe_splay=0.0, fur=0.0,
    hair=(0.16, 0.10, 0.06), skin=(0.46, 0.31, 0.22), wrap=(0.38, 0.28, 0.17), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=0.7, forearm=0.88, shin=0.88,
    chin=0.0, midface=0.5, vault=0.3, bun=0.0, beard=0.0, long_hair=0.1,
    human_face=True, human_body=True, muscles=True, max_tris=6500, voxel=0.010, fine_tris=4000,
)

if __name__ == "__main__":
    q.main(SPEC)
