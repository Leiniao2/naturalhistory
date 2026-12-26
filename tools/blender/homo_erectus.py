"""
Procedural Homo erectus (Pleistocene, Africa and Asia): a tall, long-legged, lean walker with a low, long skull, a continuous heavy brow ridge, a flat sloping forehead, no chin and dark skin, with a hide wrap.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_erectus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoErectus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402

SPEC = q.Spec(
    name="HomoErectus",
    stature=1.65, leg=0.485, arm=0.42, shoulder=0.15, hip=0.115, chest=0.105, belly=1.0, bulk=1.05,
    head=0.066, muzzle=0.2, brow=1.0, forehead=0.0, stoop=2, toe_splay=0.0, fur=0.0,
    hair=(0.13, 0.08, 0.05), skin=(0.44, 0.29, 0.21), wrap=(0.42, 0.30, 0.18), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=1.1,
    chin=0.0, midface=0.6, vault=0.5, bun=0.4, beard=0.3, long_hair=0.2,
    human_face=True, human_body=True, muscles=True, max_tris=6500, voxel=0.010, fine_tris=4000,
)

if __name__ == "__main__":
    q.main(SPEC)
