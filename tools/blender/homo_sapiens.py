"""
Procedural modern human (Homo sapiens, Late Pleistocene to today) for map colonies.

A tall, slender human with long legs, a high, rounded skull over a small flat face, a faint
brow, a small projecting nose and a chin. Shown walking upright, with dark hair, brown skin
and a hide wrap round the waist. Built with nh_neo_hominin.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_sapiens.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/HomoSapiens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_hominin as q  # noqa: E402

SPEC = q.Spec(
    name="HomoSapiens",
    stature=1.72, leg=0.50, arm=0.43, shoulder=0.145, hip=0.11, chest=0.10, belly=1.0, bulk=1.05,
    head=0.072, muzzle=0.12, brow=0.2, forehead=1.0, stoop=1, toe_splay=0.0, fur=0.0,
    hair=(0.10, 0.07, 0.05), skin=(0.55, 0.38, 0.27), wrap=(0.50, 0.36, 0.22), shag=0.004, voxel=0.014,
    sclera=(0.92, 0.90, 0.86), eye=0.15, eye_sink=0.02, nose=0.7,
)

if __name__ == "__main__":
    q.main(SPEC)
