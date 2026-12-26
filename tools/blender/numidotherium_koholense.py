"""
Procedural Numidotherium koholense (Numidotherium) for map colonies.

A tapir-sized early proboscidean with a short trunk or snout pad, small ears and short tusks.
Built from the shared proboscidean body plan in nh_vg_proboscid.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/numidotherium_koholense.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NumidotheriumKoholense.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_proboscid as pb  # noqa: E402

PARAMS = {'L': 1.7,
 'H': 0.95,
 'rx': 0.3,
 'rz': 0.36,
 'leg_r': 0.09,
 'leg_x': 0.7,
 'bend': 0.04,
 'head_len': 0.6,
 'head_w': 0.16,
 'head_h': 0.2,
 'head_z': 0.82,
 'trunk': 0.0,
 'tusk': {'len': 0.2, 'rad': 0.02, 'pitch': 65, 'curve': 40, 'splay': 4, 'gap': 0.06, 'dy': 0.1, 'dz': -0.03},
 'tusk2': {'len': 0.18,
           'rad': 0.018,
           'pitch': 10,
           'curve': 5,
           'splay': 1,
           'gap': 0.04,
           'dy': 0.12,
           'dz': -0.12},
 'ear': (0.12, 0.14),
 'skin': (0.38, 0.3, 0.24),
 'dark': (0.22, 0.17, 0.13),
 'tail': 0.4,
 'toes': 4,
 'toe_r': 0.025}


def build():
    return pb.build_proboscid("NumidotheriumKoholense", PARAMS)


if __name__ == "__main__":
    nh.run(build, "NumidotheriumKoholense", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
