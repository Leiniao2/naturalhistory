"""
Procedural Scelidotherium leptocephalum (Pleistocene of the pampas of Argentina, Uruguay and
Bolivia) for map colonies: a scelidotheriine (mylodontoid) ground sloth about 2.5 m long and
roughly 600-1000 kg, lighter built than Mylodon and Glossotherium, a digger of burrows.

Built with the ground-sloth body in glossotherium_robustum.py (run_sloth). Its signature is the
skull: long, low and narrow, almost tubular, the snout tapering forward (the "leptocephalus",
slender head), the lower jaw long with a short spout. A slimmer trunk, a narrower pelvis, strong
digging fore claws on the outer edge of the hand, a moderately long tail, a shaggy grey-brown
coat with small dermal ossicles. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/scelidotherium_leptocephalum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ScelidotheriumLeptocephalum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glossotherium_robustum as G  # noqa: E402

SPEC = G.SlothSpec(
    name="ScelidotheriumLeptocephalum",
    voxel=0.0090, max_tris=14000,
    bulk=0.84, hip_w=1.0, chest=0.95, length=1.0, leg=0.95, fore_len=1.0, hind_thick=0.88, fore_thick=0.9,
    head_k=1.10, snout_len=1.75, snout_w=0.70, snout_d=0.80, jaw_d=0.85, head_y=-0.80, head_z=0.56, head_pitch=14,
    tail_k=0.85, tail_len=1.0, hair_len=1.0, claw_k=1.0, big_claws=1.15, ossicles=0.6,
    coat=(0.30, 0.25, 0.19), coat_tip=(0.48, 0.41, 0.32), underfur=(0.15, 0.12, 0.09),
    face=(0.22, 0.18, 0.14), skin=(0.24, 0.21, 0.19),
)

if __name__ == "__main__":
    G.run_sloth(SPEC)
