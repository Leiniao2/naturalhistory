"""
Procedural Daouitherium rebouli (Daouitherium) for map colonies.

A pig-to-tapir-sized early elephant relative with low ridged teeth and a short, flexible snout.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/daouitherium_rebouli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaouitheriumRebouli.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 1.2,
 'H': 0.65,
 'rx': 0.22,
 'rz': 0.26,
 'leg_r': 0.06,
 'leg_x': 0.7,
 'bend': 0.05,
 'head_len': 0.45,
 'head_w': 0.12,
 'head_h': 0.14,
 'head_z': 0.8,
 'trunk': 0.0,
 'tusk': {'len': 0.1,
          'rad': 0.014,
          'pitch': 65,
          'curve': 30,
          'splay': 4,
          'gap': 0.04,
          'dy': 0.08,
          'dz': -0.02},
 'ear': (0.09, 0.1),
 'skin': (0.4, 0.31, 0.24),
 'dark': (0.24, 0.18, 0.14),
 'tail': 0.3,
 'toes': 4,
 'toe_r': 0.018}


def build():
    return pb.build_proboscid("DaouitheriumRebouli", PARAMS)


if __name__ == "__main__":
    nh.run(build, "DaouitheriumRebouli", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
