"""
Procedural Oreopithecus bambolii (Late Miocene Italy): a small, leaf-eating swamp-forest ape (about 30-35 kg) with a narrow face, small brow, long arms and grey-brown fur.

Re-uses the chimpanzee body (nh_ape_variants.py): a small light chimp frame with grey fur and narrow face.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/oreopithecus_bambolii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Oreopithecus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ape_variants as v  # noqa: E402

v.run("Oreopithecus", scale=(0.78, 0.86, 0.90), fur=(0.09, 0.085, 0.08), sheen=(0.17, 0.16, 0.15), skin=(0.28, 0.20, 0.17), skin_dark=(0.15, 0.11, 0.09))
