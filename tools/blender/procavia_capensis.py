"""
Procedural Procavia capensis (Rock Hyrax) for map colonies.

A stout, tailless, rabbit-sized grey-brown animal with a blunt face, small round ears and short legs.
Built from the shared small-afrothere body plan in nh_vg_small.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/procavia_capensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProcaviaCapensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_small as sm  # noqa: E402

PARAMS = {'L': 0.5,
 'rx': 0.12,
 'rz': 0.115,
 'leg_len': 0.05,
 'leg_r': 0.028,
 'head': (0.075, 0.07, 0.07),
 'head_z': 0.0,
 'ear': (0.012, 0.028, 0.028, -0.005, 0.0),
 'eye': 0.011,
 'top': (0.43, 0.35, 0.27),
 'belly': (0.72, 0.66, 0.55),
 'whisk': 3,
 'tusk': 0.02}


def build():
    return sm.build_small("ProcaviaCapensis", PARAMS)


if __name__ == "__main__":
    nh.run(build, "ProcaviaCapensis", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
