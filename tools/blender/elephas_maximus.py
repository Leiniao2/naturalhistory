"""
Procedural Elephas maximus (Asian Elephant) for map colonies.

Smaller-eared and twin-domed, with a humped back and a single finger at the trunk tip; a bull with moderate tusks.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/elephas_maximus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ElephasMaximus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 3.3,
 'H': 2.75,
 'rx': 0.62,
 'rz': 0.78,
 'leg_r': 0.21,
 'head_len': 0.95,
 'head_w': 0.36,
 'head_h': 0.5,
 'head_z': 0.9,
 'dome': 0.18,
 'twin': True,
 'trunk': 1.9,
 'trunk_r': 0.15,
 'trunk_end': 0.05,
 'trunk_curl': 0.2,
 'tusk': {'len': 1.0, 'rad': 0.05, 'pitch': 60, 'curve': 50, 'splay': 5, 'gap': 0.17, 'dy': 0.3, 'dz': 0.0},
 'ear': (0.45, 0.5),
 'ear_tilt': 8,
 'skin': (0.45, 0.4, 0.35),
 'dark': (0.28, 0.25, 0.22),
 'tail': 1.1,
 'toes': 5}


def build():
    return pb.build_proboscid("ElephasMaximus", PARAMS)


if __name__ == "__main__":
    nh.run(build, "ElephasMaximus", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
