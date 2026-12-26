"""
Procedural western gorilla (Gorilla gorilla, equatorial Africa): a huge, barrel-chested knuckle-walker with a massive head crowned by a sagittal crest, a heavy brow, a jutting jaw and a coat of dark brown-grey hair.

Re-uses the chimpanzee body (nh_ape_variants.py): much bulkier, big shoulders and chest, crest and jaw.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gorilla_gorilla.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gorilla.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ape_variants as v  # noqa: E402

v.run("Gorilla", scale=(1.38, 1.22, 1.10), fur=(0.06, 0.055, 0.05), sheen=(0.10, 0.09, 0.085), skin=(0.09, 0.075, 0.07), skin_dark=(0.05, 0.04, 0.04), crest=1.0, hump=1.0, jaw=1.0, brow=0.0, bulk_chest=1.0)
