"""
Procedural Dryopithecus fontani (Miocene Europe): a medium-sized forest ape, lighter than a chimpanzee, long-armed and fruit-eating, with a pale reddish-brown coat.

Re-uses the chimpanzee body (nh_ape_variants.py): a smaller, lighter chimp frame with a reddish coat.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dryopithecus_fontani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dryopithecus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ape_variants as v  # noqa: E402

v.run("Dryopithecus", scale=(0.92, 0.95, 0.95), fur=(0.22, 0.09, 0.04), sheen=(0.36, 0.17, 0.07), skin=(0.30, 0.21, 0.17), skin_dark=(0.16, 0.11, 0.09))
