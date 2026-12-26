"""
Procedural Paranthropus robustus (Early Pleistocene, South Africa): a stocky, smaller robust australopith with a low sagittal crest, wide cheeks and a deep jaw.

Re-uses the Australopithecus afarensis body (nh_hominin_aus.py): a small sagittal crest, flaring cheeks and a deep jaw, smaller than boisei.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/paranthropus_robustus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ParanthropusRobustus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_hominin_aus as h  # noqa: E402

h.run("ParanthropusRobustus", stature=1.2, hair=(0.17, 0.10, 0.06), skin=(0.46, 0.33, 0.26), face=(0.38, 0.28, 0.22), brain=0.95, crest=0.55, cheeks=0.7, jaw=0.8)
