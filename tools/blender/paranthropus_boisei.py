"""
Procedural Paranthropus boisei (Early Pleistocene, East Africa; 'Nutcracker Man'): a heavily built australopith with a tall sagittal crest, wide flaring cheekbones, a deep jaw and a dished face.

Re-uses the Australopithecus afarensis body (nh_hominin_aus.py): a big sagittal crest, flaring cheeks and a huge jaw.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/paranthropus_boisei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ParanthropusBoisei.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_hominin_aus as h  # noqa: E402

h.run("ParanthropusBoisei", stature=1.35, hair=(0.12, 0.08, 0.055), skin=(0.40, 0.29, 0.23), face=(0.34, 0.25, 0.20), brain=0.95, crest=1.0, cheeks=1.0, jaw=1.0)
