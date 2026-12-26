"""
Procedural Loxodonta cyclotis (African Forest Elephant) for map colonies.

Small, with rounded ears and straight, thin, downward-pointing tusks.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/loxodonta_cyclotis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LoxodontaCyclotis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 2.9,
 'H': 2.2,
 'rx': 0.52,
 'rz': 0.66,
 'leg_r': 0.18,
 'head_len': 0.85,
 'head_w': 0.32,
 'head_h': 0.46,
 'head_z': 0.92,
 'trunk': 1.6,
 'trunk_r': 0.12,
 'trunk_end': 0.06,
 'trunk_curl': 0.2,
 'tusk': {'len': 1.3, 'rad': 0.04, 'pitch': 82, 'curve': 8, 'splay': 2, 'gap': 0.17, 'dy': 0.35, 'dz': 0.0},
 'ear': (0.55, 0.6),
 'ear_tilt': 22,
 'skin': (0.43, 0.38, 0.34),
 'dark': (0.26, 0.23, 0.21),
 'tail': 1.0,
 'toes': 4}


def build():
    return pb.build_proboscid("LoxodontaCyclotis", PARAMS)


if __name__ == "__main__":
    nh.run(build, "LoxodontaCyclotis", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
