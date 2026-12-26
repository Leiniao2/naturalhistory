"""
Procedural Homo naledi (Middle Pleistocene, South Africa): a small, slender human about 1.45 m tall with a small, rounded braincase, a human-like body and legs, long arms and curved climbing fingers, and no chin.

Built with nh_neo_hominin.py (same anatomical human body as the Neanderthal and modern human
models). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_naledi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoNaledi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402

SPEC = q.Spec(
    name="HomoNaledi",
    stature=1.44, leg=0.45, arm=0.46, shoulder=0.14, hip=0.11, chest=0.10, belly=1.0, bulk=0.92,
    head=0.056, muzzle=0.3, brow=0.6, forehead=0.0, stoop=3, toe_splay=0.0, fur=0.0,
    hair=(0.15, 0.09, 0.055), skin=(0.44, 0.30, 0.21), wrap=(0.38, 0.28, 0.17), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=0.8, forearm=0.84, shin=0.94,
    chin=0.0, midface=0.4, vault=0.3, bun=0.0, beard=0.0, long_hair=0.2,
    human_face=True, human_body=True, muscles=True, max_tris=6500, voxel=0.010, fine_tris=4000,
)

if __name__ == "__main__":
    q.main(SPEC)
