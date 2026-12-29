"""
Procedural Mylodon darwinii (Late Pleistocene of Patagonia and the southern Andes, ~1 Ma -
~10 ka) for map colonies: a mylodontid ground sloth about 3 m long and 1-2 tonnes, named for
Charles Darwin, known also from dung, hair and hide preserved in the Cueva del Milodon (Chile).

Built with the ground-sloth body in glossotherium_robustum.py (run_sloth): a barrel trunk
swelling into a broad pelvis (hips the highest point), short massive limbs on the outer edges
of hands and feet, claws folded in, a thick tapering tail, and a head on a short neck. Mylodon
differs from Glossotherium in a longer, narrower skull and a less flared muzzle (still broad,
for grazing) and ordinary-sized fore claws. The preserved hide shows dense, coarse,
yellowish- to reddish-brown hair over skin packed with pea-sized bony ossicles. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/mylodon_darwinii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MylodonDarwinii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glossotherium_robustum as G  # noqa: E402

SPEC = G.SlothSpec(
    name="MylodonDarwinii",
    voxel=0.0095, max_tris=15000,
    bulk=0.98, hip_w=1.05, chest=0.95, length=1.02, leg=0.92, fore_len=0.95, hind_thick=1.0,
    head_k=1.25, snout_len=1.05, snout_w=1.20, snout_d=1.05, jaw_d=1.0, head_y=-0.80, head_z=0.58, head_pitch=10,
    tail_k=1.0, tail_len=0.95, hair_len=1.25, claw_k=1.0, big_claws=1.0, ossicles=1.0,
    coat=(0.42, 0.29, 0.14), coat_tip=(0.62, 0.47, 0.26), underfur=(0.20, 0.13, 0.065),
    face=(0.25, 0.17, 0.10), skin=(0.24, 0.21, 0.19),
)

if __name__ == "__main__":
    G.run_sloth(SPEC)
