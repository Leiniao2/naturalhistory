"""
Procedural Oreopithecus bambolii (late Miocene, ~8.3-6.7 Ma, the Tusco-Sardinian island of
Tuscany and Sardinia): a 30-35 kg island ape, long-armed and short-legged, climbing and
suspensory in the swamp forests (the Baccinello lignites), walking on the ground on flat palms.

Built with the great-ape body in gorilla_gorilla.py (run_ape). Known from the complete skeleton
IGF 11778 (Hürzeler 1958) and many jaws: a short trunk, very long arms and long, slender
fingers, short legs, a short, nearly flat face with a small snout and small canines, a
rounded braincase with a low sagittal crest in males, small orbits under a modest brow. Coat
colour unknown: a dark grey-brown is a reconstruction choice. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/oreopithecus_bambolii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Oreopithecus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gorilla_gorilla as G  # noqa: E402

G.run_ape(
    "Oreopithecus",
    torso_len=0.90, trunk=0.72, chest=(0.19, 0.19, 0.22), belly=(0.16, 0.20, 0.15), rump=(0.16, 0.13, 0.14), belly_z=0.7, rump_z=0.62,
    hump=0.0, arm_r=0.062, arm_x=0.19, leg_r=0.072, hand=1.05, hand_style="palm", finger=1.35,
    hsc=1.10, head_drop=0.03, crest=0.30, brow=0.40, muzzle=0.05, muzzle_w=0.80, nose="flat", ear=0.45, jaw=0.45,
    lips=0.6, eye_sink=0.2, eye=0.0085,
    fur=(0.065, 0.055, 0.045), fur_tip=(0.15, 0.13, 0.10), saddle=None, crown=None,
    face=(0.17, 0.12, 0.10), face_dark=(0.08, 0.06, 0.05), lip=(0.14, 0.09, 0.08),
    iris=(0.28, 0.15, 0.05), chest_bare=0.0, shag=0.9, max_tris=6000, head_tris=4300,
)
