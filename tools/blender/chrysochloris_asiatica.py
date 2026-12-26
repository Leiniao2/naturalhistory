"""
Procedural Chrysochloris asiatica (Cape Golden Mole) for map colonies.

A palm-sized, blind, earless burrower in dense iridescent fur, with a leathery nose shield and a huge digging claw on each forefoot.
Built from the shared small-afrothere body plan in nh_vg_small.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/chrysochloris_asiatica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChrysochlorisAsiatica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_small as sm  # noqa: E402

PARAMS = {'L': 0.12,
 'rx': 0.028,
 'rz': 0.026,
 'leg_len': 0.006,
 'leg_r': 0.007,
 'leg_x': 0.8,
 'big_front': 1.4,
 'head': (0.025, 0.022, 0.02),
 'head_z': -0.002,
 'nose': (0.02, 0.014, 0.01),
 'blind': True,
 'claws': 0.013,
 'top': (0.33, 0.27, 0.22),
 'belly': (0.55, 0.47, 0.38),
 'sheen': (0.28, 0.34, 0.28)}


def build():
    return sm.build_small("ChrysochlorisAsiatica", PARAMS)


if __name__ == "__main__":
    nh.run(build, "ChrysochlorisAsiatica", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
