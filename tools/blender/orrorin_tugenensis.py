"""
Procedural Orrorin tugenensis (Late Miocene, about 6 million years ago, Kenya): a chimpanzee-sized early biped with a small braincase and a prognathic face, thick dark hair.

Re-uses the Australopithecus afarensis body (nh_hominin_aus.py): a smaller, chimp-sized stature, darker coat and a small braincase.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/orrorin_tugenensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OrrorinTugenensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_hominin_aus as h  # noqa: E402

h.run("OrrorinTugenensis", stature=1.0, hair=(0.08, 0.055, 0.04), skin=(0.42, 0.30, 0.24), face=(0.30, 0.22, 0.18), brain=0.88)
