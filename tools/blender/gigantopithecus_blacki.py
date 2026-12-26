"""
Procedural Gigantopithecus blacki (Pleistocene southern China): the largest ape that ever lived, shown as a vast gorilla-like forest ape with a massive jaw, thick neck and shoulders and coarse dark hair.

Re-uses the chimpanzee body (nh_ape_variants.py): scaled up far larger than the gorilla, jaw and brow heavy, sandy-brown hair.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gigantopithecus_blacki.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GigantopithecusBlacki.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ape_variants as v  # noqa: E402

v.run("GigantopithecusBlacki", scale=(1.9, 1.55, 1.55), fur=(0.13, 0.085, 0.05), sheen=(0.20, 0.13, 0.08), skin=(0.12, 0.09, 0.08), skin_dark=(0.07, 0.05, 0.045), crest=0.5, hump=1.0, jaw=1.6, brow=0.0, bulk_chest=1.0)
