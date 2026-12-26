"""
Procedural Elephantulus myurus (Eastern Rock Elephant Shrew) for map colonies.

A mouse-to-rat-sized, long-legged insect eater with a long, flexible, trunk-like snout, large eyes and a long thin tail.
Built from the shared small-afrothere body plan in nh_vg_small.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/elephantulus_myurus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ElephantulusMyurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_small as sm  # noqa: E402

PARAMS = {'L': 0.13,
 'rx': 0.03,
 'rz': 0.03,
 'leg_len': 0.05,
 'leg_r': 0.006,
 'leg_x': 0.7,
 'hind': 1.5,
 'arch': 0.012,
 'head': (0.03, 0.022, 0.022),
 'head_z': 0.004,
 'snout': (0.055, 0.007, 0.02),
 'ear': (0.004, 0.014, 0.016, 0.005, 0.0),
 'eye': 0.0075,
 'eye_ring': True,
 'tail': (0.14, 0.004, 0.01, 0.025),
 'top': (0.52, 0.36, 0.22),
 'belly': (0.88, 0.84, 0.76),
 'whisk': 2}


def build():
    return sm.build_small("ElephantulusMyurus", PARAMS)


if __name__ == "__main__":
    nh.run(build, "ElephantulusMyurus", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
