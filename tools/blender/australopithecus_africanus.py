"""
Procedural Australopithecus africanus (Pliocene, South Africa; the Taung Child): a gracile australopith about 1.3-1.4 m tall with a rounder braincase, a flatter face and a lighter brow than afarensis.

Re-uses the Australopithecus afarensis body (nh_hominin_aus.py): taller than Lucy, a slightly larger braincase, rusty-brown hair.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/australopithecus_africanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AustralopithecusAfricanus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_hominin_aus as h  # noqa: E402

h.run("AustralopithecusAfricanus", stature=1.3, hair=(0.20, 0.11, 0.06), skin=(0.52, 0.38, 0.30), face=(0.46, 0.34, 0.27), brain=1.08)
