"""
Procedural Palaeoloxodon namadicus (Narmada Elephant) for map colonies.

A giant straight-tusked elephant with a very tall forehead crest and slender legs.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeoloxodon_namadicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeoloxodonNamadicus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 5.0,
 'H': 4.4,
 'rx': 0.95,
 'rz': 1.2,
 'leg_r': 0.3,
 'head_len': 1.5,
 'head_w': 0.55,
 'head_h': 0.8,
 'head_z': 0.88,
 'dome': 0.55,
 'twin': False,
 'trunk': 3.0,
 'trunk_r': 0.22,
 'trunk_end': 0.04,
 'trunk_curl': 0.15,
 'tusk': {'len': 3.6, 'rad': 0.085, 'pitch': 40, 'curve': 36, 'splay': 3, 'gap': 0.28, 'dy': 0.5, 'dz': 0.0},
 'ear': (0.7, 0.8),
 'ear_tilt': 14,
 'skin': (0.46, 0.4, 0.34),
 'dark': (0.28, 0.25, 0.22),
 'tail': 1.6,
 'toes': 4,
 'toe_r': 0.08}


def build():
    return pb.build_proboscid("PalaeoloxodonNamadicus", PARAMS)


if __name__ == "__main__":
    nh.run(build, "PalaeoloxodonNamadicus", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
