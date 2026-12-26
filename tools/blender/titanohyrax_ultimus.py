"""
Procedural Titanohyrax ultimus (Titanohyrax) for map colonies.

A giant hyrax the size of a large pig or small hippo, with a long body, short legs, a long head and no tail to speak of.
Built from the shared small-afrothere body plan in nh_vg_small.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/titanohyrax_ultimus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TitanohyraxUltimus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_small as sm  # noqa: E402

PARAMS = {'L': 2.2,
 'rx': 0.48,
 'rz': 0.46,
 'leg_len': 0.3,
 'leg_r': 0.11,
 'leg_x': 0.72,
 'head': (0.42, 0.26, 0.26),
 'head_z': 0.02,
 'snout': (0.18, 0.13, 0.05),
 'ear': (0.04, 0.09, 0.09, -0.02, 0.03),
 'eye': 0.03,
 'top': (0.4, 0.33, 0.26),
 'belly': (0.62, 0.55, 0.45),
 'tusk': 0.07}


def build():
    return sm.build_small("TitanohyraxUltimus", PARAMS)


if __name__ == "__main__":
    nh.run(build, "TitanohyraxUltimus", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
