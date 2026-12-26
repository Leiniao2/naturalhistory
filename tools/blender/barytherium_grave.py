"""
Procedural Barytherium grave (Barytherium) for map colonies.

A heavy, short-legged, long-headed early proboscidean with no real trunk, a mobile snout and short tusks in both jaws.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/barytherium_grave.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BarytheriumGrave.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 2.6,
 'H': 1.9,
 'rx': 0.62,
 'rz': 0.72,
 'leg_r': 0.23,
 'leg_x': 0.7,
 'head_len': 1.15,
 'head_w': 0.34,
 'head_h': 0.4,
 'head_z': 0.78,
 'trunk': 0.0,
 'tusk': {'len': 0.5, 'rad': 0.04, 'pitch': 70, 'curve': 55, 'splay': 5, 'gap': 0.13, 'dy': 0.2, 'dz': -0.05},
 'tusk2': {'len': 0.45,
           'rad': 0.04,
           'pitch': 15,
           'curve': 10,
           'splay': 2,
           'gap': 0.1,
           'dy': 0.25,
           'dz': -0.22},
 'ear': (0.22, 0.25),
 'skin': (0.46, 0.4, 0.34),
 'dark': (0.28, 0.24, 0.2),
 'tail': 0.8,
 'toes': 5,
 'toe_r': 0.05}


def build():
    return pb.build_proboscid("BarytheriumGrave", PARAMS)


if __name__ == "__main__":
    nh.run(build, "BarytheriumGrave", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
