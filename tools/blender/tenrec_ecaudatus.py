"""
Procedural Tenrec ecaudatus (Tailless Tenrec) for map colonies.

A hedgehog-sized, tailless Madagascan insectivore with a long pointed snout, coarse bristles and sharp spines over the neck and shoulders.
Built from the shared small-afrothere body plan in nh_vg_small.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tenrec_ecaudatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TenrecEcaudatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_small as sm  # noqa: E402

PARAMS = {'L': 0.36,
 'rx': 0.095,
 'rz': 0.085,
 'leg_len': 0.04,
 'leg_r': 0.016,
 'leg_x': 0.7,
 'head': (0.07, 0.055, 0.05),
 'head_z': -0.005,
 'snout': (0.07, 0.025, 0.01),
 'ear': (0.008, 0.018, 0.018, -0.004, 0.0),
 'eye': 0.008,
 'spines': 90,
 'spine_len': 0.045,
 'top': (0.45, 0.38, 0.28),
 'belly': (0.8, 0.75, 0.62),
 'whisk': 3}


def build():
    return sm.build_small("TenrecEcaudatus", PARAMS)


if __name__ == "__main__":
    nh.run(build, "TenrecEcaudatus", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
