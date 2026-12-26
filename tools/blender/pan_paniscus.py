"""
Procedural bonobo (Pan paniscus, Congo Basin): a slimmer, longer-legged chimpanzee-like ape with a black face, pink lips and a long black coat.

Re-uses the chimpanzee body (nh_ape_variants.py): narrower, lighter build, longer legs, black face.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pan_paniscus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bonobo.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ape_variants as v  # noqa: E402

v.run("Bonobo", scale=(0.88, 0.95, 1.08), fur=(0.03, 0.028, 0.026), sheen=(0.06, 0.05, 0.045), skin=(0.12, 0.09, 0.08), skin_dark=(0.07, 0.05, 0.045), lip=(0.55, 0.28, 0.26))
